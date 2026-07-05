import json
from datetime import datetime, time

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Count, Max, Min
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView

from ..models import Station
from ..models.reading import SensorReading
from ..models.sensor import (
    AnalogChannelConfig,
    EncoderChannelConfig,
    DigitalInputConfig,
    RS485Bus1SensorConfig,
    RS485Bus2SensorConfig,
    ModbusTcpSensorConfig,
    IEC62056SensorConfig,
)

_ACTIVE_CHANNEL_SOURCES = [
    (AnalogChannelConfig,      "analog",   "display_name"),
    (EncoderChannelConfig,     "encoder",  "display_name"),
    (DigitalInputConfig,       "di",       "display_name"),
    (RS485Bus1SensorConfig,    "rs485_1",  "sensor_name"),
    (RS485Bus2SensorConfig,    "rs485_2",  "sensor_name"),
    (ModbusTcpSensorConfig,    "tcp",      "sensor_name"),
    (IEC62056SensorConfig,     "iec62056", "sensor_name"),
]


def _get_active_channels(station_id):
    """Trả về dict {(channel_type, channel_code): label} cho các kênh active."""
    active = {}
    for model, ch_type, name_field in _ACTIVE_CHANNEL_SOURCES:
        qs = model.objects.filter(
            station_id=station_id, is_active=True
        ).values_list("channel_code", name_field)
        for code, name in qs:
            code = str(code)
            label = (name or "").strip() or code
            active[(ch_type, code)] = f"{code} - {label}"
    return active


class StationReadingsView(LoginRequiredMixin, TemplateView):
    """Trang xem dữ liệu SensorReading theo phiên (batch) — server-side pagination."""
    template_name = "station/readings.html"
    login_url = reverse_lazy("login")
    BATCHES_PER_PAGE = 30

    def get(self, request, *args, **kwargs):
        ctx = self.get_context_data(**kwargs)
        if request.GET.get("ajax") == "1":
            return render(request, "station/partials/readings_table.html", ctx)
        return self.render_to_response(ctx)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        station = Station.objects.get(pk=self.kwargs["pk"])
        ctx["station"] = station
        ctx["segment"] = "readings"

        # ── Filters ──
        date_str = self.request.GET.get("date", "")
        channel_type = self.request.GET.get("channel_type", "")
        ingest_type = self.request.GET.get("ingest_type", "")
        ctx["filter_date"] = date_str
        ctx["filter_channel"] = channel_type
        ctx["filter_ingest"] = ingest_type

        qs = SensorReading.objects.filter(station=station)

        # Luôn dùng measured_at (backfill đã mang ts đúng từ firmware)
        # Backfill không có default date filter — chỉ filter khi user chọn ngày cụ thể
        if date_str:
            try:
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                day_start = timezone.make_aware(datetime.combine(dt, time.min))
                day_end = day_start + timezone.timedelta(days=1)
                qs = qs.filter(measured_at__gte=day_start, measured_at__lt=day_end)
            except ValueError:
                pass
        elif ingest_type != SensorReading.INGEST_BACKFILL:
            # Realtime / tất cả: mặc định hôm nay
            now = timezone.localtime()
            day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timezone.timedelta(days=1)
            qs = qs.filter(measured_at__gte=day_start, measured_at__lt=day_end)
            ctx["filter_date"] = now.strftime("%Y-%m-%d")

        if channel_type:
            qs = qs.filter(channel_type=channel_type)

        if ingest_type in (SensorReading.INGEST_REALTIME, SensorReading.INGEST_BACKFILL):
            qs = qs.filter(ingest_type=ingest_type)

        # ── Group by batch ──
        batch_list = list(
            qs.values("batch_id", "ingest_type")
            .annotate(
                count=Count("id"),
                first_ts=Min("measured_at"),
                received=Min("received_at"),
            )
            .order_by("-first_ts")
        )
        batch_ts_map = {
            (b["batch_id"], b["ingest_type"]): b["first_ts"]
            for b in batch_list
            if b["first_ts"]
        }

        # Tính gap + delay
        stats = {"total": len(batch_list), "ok": 0, "warn": 0, "miss": 0}
        for i, b in enumerate(batch_list):
            # Delay
            if b["received"] and b["first_ts"]:
                b["delay"] = int((b["received"] - b["first_ts"]).total_seconds())
            else:
                b["delay"] = None

            # Gap so với batch tiếp theo (cũ hơn)
            if i + 1 < len(batch_list):
                next_ts = batch_list[i + 1]["first_ts"]
                if b["first_ts"] and next_ts:
                    b["gap"] = int((b["first_ts"] - next_ts).total_seconds())
                else:
                    b["gap"] = None
            else:
                b["gap"] = None

            # Stats
            if b["gap"] is not None:
                if b["gap"] > 300:
                    stats["miss"] += 1
                elif b["gap"] > 120:
                    stats["warn"] += 1
                else:
                    stats["ok"] += 1

        ctx["stats"] = stats

        # ── Paginate ──
        paginator = Paginator(batch_list, self.BATCHES_PER_PAGE)
        page_num = self.request.GET.get("page", 1)
        page_obj = paginator.get_page(page_num)

        # Build tập kênh active của trạm (1 query nhóm, dùng chung cho mọi batch)
        active_channels = _get_active_channels(station.id)

        # ── Chart data: mỗi kênh active = 1 series, căn theo bộ timestamp batch chung ──
        from collections import defaultdict
        channel_points = defaultdict(dict)  # key: (ch_type, ch_code) -> {ts_ms: {y, source}}
        all_timestamps = set()
        chart_qs = (
            qs.filter(
                channel_type__in=list({ct for ct, _ in active_channels}),
            )
            .order_by("measured_at")
            .values_list(
                "channel_type", "channel_code", "real_value",
                "batch_id", "ingest_type", "measured_at",
            )
        )
        for ch_type, ch_code, real_val, batch_id, ingest, measured_at in chart_qs:
            if (ch_type, ch_code) not in active_channels:
                continue
            if real_val is None:
                continue
            ts = batch_ts_map.get((batch_id, ingest)) or measured_at
            if ts is None:
                continue
            ts_ms = int(ts.timestamp() * 1000)
            all_timestamps.add(ts_ms)
            existing = channel_points[(ch_type, ch_code)].get(ts_ms)
            source = "backfill" if ingest == SensorReading.INGEST_BACKFILL else "live"

            # Nếu hiếm khi trùng timestamp giữa live/backfill, ưu tiên live.
            if existing and existing["source"] == "live" and source == "backfill":
                continue
            channel_points[(ch_type, ch_code)][ts_ms] = {
                "y": float(real_val),
                "source": source,
            }

        chart_series = []
        sorted_ts = sorted(all_timestamps)
        for key in sorted(channel_points.keys(), key=lambda x: (x[0], x[1])):
            label = active_channels.get(key, key[1])
            point_map = channel_points[key]
            chart_series.append({
                "name": label,
                "data": [
                    {
                        "x": ts_ms,
                        "y": point_map[ts_ms]["y"] if ts_ms in point_map else None,
                        "source": point_map[ts_ms]["source"] if ts_ms in point_map else None,
                    }
                    for ts_ms in sorted_ts
                ],
            })

        ctx["chart_series_json"] = json.dumps(chart_series)

        # Load channels cho mỗi batch trên trang hiện tại
        for b in page_obj:
            readings = (
                qs.filter(batch_id=b["batch_id"])
                .order_by("channel_type", "channel_code")
                .values_list(
                    "channel_type", "channel_code",
                    "raw_value", "real_value", "measured_at",
                )
            )
            b["channels"] = [
                {
                    "type": r[0], "code": r[1],
                    "raw": r[2], "real": r[3],
                    "ts": timezone.localtime(r[4]).strftime("%H:%M:%S %d/%m") if r[4] else "",
                }
                for r in readings
                if (r[0], r[1]) in active_channels
            ]
            b["active_count"] = len(b["channels"])

        ctx["page_obj"] = page_obj
        ctx["paginator"] = paginator
        ctx["channel_types"] = SensorReading.CHANNEL_TYPE_CHOICES
        ctx["ingest_choices"] = SensorReading.INGEST_TYPE_CHOICES
        return ctx


# ───────────────────────────────────────────────────────────────────────
# Export API: trả JSON cho modal preview / download (Luckysheet + SheetJS)
# ───────────────────────────────────────────────────────────────────────
class StationReadingsExportApiView(LoginRequiredMixin, TemplateView):
    """Trả JSON: 1 batch = 1 dòng, mỗi sensor active = 2 cột (raw + real).

    Query params:
      - from=YYYY-MM-DD       (bắt buộc)
      - to=YYYY-MM-DD         (bắt buộc, cùng ngày = 1 ngày)
      - frequency=raw|1m|5m|15m|30m|1h|3h|1d   (mặc định raw)
      - ingest=all|realtime|backfill           (mặc định all)
    """
    login_url = reverse_lazy("login")

    FREQ_BUCKET_SECONDS = {
        "raw": 0,
        "1m": 60, "5m": 300, "10m": 600, "15m": 900, "30m": 1800,
        "1h": 3600, "3h": 10800, "1d": 86400,
    }
    MAX_DAYS = 31
    MAX_ROWS = 5000

    def get(self, request, *args, **kwargs):
        from django.http import JsonResponse
        from collections import defaultdict

        try:
            station = Station.objects.get(pk=self.kwargs["pk"])
        except Station.DoesNotExist:
            return JsonResponse({"error": "Trạm không tồn tại."}, status=404)

        from_str = request.GET.get("from", "")
        to_str = request.GET.get("to", "")
        freq = request.GET.get("frequency", "raw")
        ingest = request.GET.get("ingest", "all")

        if freq not in self.FREQ_BUCKET_SECONDS:
            return JsonResponse({"error": "Tần suất không hợp lệ."}, status=400)

        try:
            d_from = datetime.strptime(from_str, "%Y-%m-%d").date()
            d_to = datetime.strptime(to_str, "%Y-%m-%d").date()
        except ValueError:
            return JsonResponse({"error": "Khoảng ngày không hợp lệ."}, status=400)

        if d_to < d_from:
            d_from, d_to = d_to, d_from
        if (d_to - d_from).days + 1 > self.MAX_DAYS:
            return JsonResponse(
                {"error": f"Vui lòng chọn tối đa {self.MAX_DAYS} ngày."}, status=400
            )

        ts_from = timezone.make_aware(datetime.combine(d_from, time.min))
        ts_to = timezone.make_aware(datetime.combine(d_to, time.min)) \
            + timezone.timedelta(days=1)

        qs = SensorReading.objects.filter(
            station=station, measured_at__gte=ts_from, measured_at__lt=ts_to
        )
        if ingest in (SensorReading.INGEST_REALTIME, SensorReading.INGEST_BACKFILL):
            qs = qs.filter(ingest_type=ingest)

        # Lấy danh sách kênh active của trạm
        active_channels = _get_active_channels(station.id)
        if not active_channels:
            return JsonResponse({
                "station": station.name, "from": from_str, "to": to_str,
                "frequency": freq, "ingest": ingest,
                "columns": [], "rows": [], "row_count": 0,
                "error": "Trạm chưa có sensor active.",
            })

        # Chỉ lấy reading thuộc kênh active
        active_pairs = list(active_channels.keys())
        active_types = {ct for ct, _ in active_pairs}
        qs = qs.filter(channel_type__in=active_types)

        # Build danh sách batch (1 batch = 1 dòng)
        batches = list(
            qs.values("batch_id", "ingest_type")
            .annotate(first_ts=Min("measured_at"))
            .order_by("first_ts")
        )

        # Bucket-down theo tần suất: chỉ giữ batch đầu tiên trong mỗi bucket
        bucket = self.FREQ_BUCKET_SECONDS[freq]
        if bucket > 0:
            seen = set()
            kept = []
            for b in batches:
                ts = b["first_ts"]
                if not ts:
                    continue
                key = int(ts.timestamp() // bucket)
                if key in seen:
                    continue
                seen.add(key)
                kept.append(b)
            batches = kept

        if len(batches) > self.MAX_ROWS:
            batches = batches[: self.MAX_ROWS]
            truncated = True
        else:
            truncated = False

        # Lấy reading của các batch được chọn (1 query)
        keys = [(b["batch_id"], b["ingest_type"]) for b in batches]
        if not keys:
            columns = self._build_columns(active_channels)
            return JsonResponse({
                "station": station.name, "from": from_str, "to": to_str,
                "frequency": freq, "ingest": ingest,
                "columns": columns, "rows": [], "row_count": 0,
                "truncated": False,
            })

        batch_ids = list({k[0] for k in keys})
        readings = qs.filter(batch_id__in=batch_ids).values_list(
            "batch_id", "ingest_type", "channel_type", "channel_code",
            "raw_value", "real_value",
        )
        # Map: (batch_id, ingest) -> {(ch_type, code): (raw, real)}
        reading_map = defaultdict(dict)
        for bid, ing, ct, cc, raw, real in readings:
            if (ct, str(cc)) not in active_channels:
                continue
            reading_map[(bid, ing)][(ct, str(cc))] = (raw, real)

        columns = self._build_columns(active_channels)

        rows = []
        for b in batches:
            ts = b["first_ts"]
            ts_str = timezone.localtime(ts).strftime("%d/%m/%Y %H:%M:%S") if ts else ""
            row = {
                "ts": ts_str,
                "ingest": "Backfill" if b["ingest_type"] == SensorReading.INGEST_BACKFILL else "Live",
            }
            channel_data = reading_map.get((b["batch_id"], b["ingest_type"]), {})
            for ch_type, ch_code in active_pairs:
                raw, real = channel_data.get((ch_type, ch_code), (None, None))
                row[f"{ch_type}__{ch_code}__raw"] = self._fmt_num(raw)
                row[f"{ch_type}__{ch_code}__real"] = self._fmt_num(real)
            rows.append(row)

        return JsonResponse({
            "station": station.name,
            "device_id": getattr(station, "device_id", "") or "",
            "from": from_str,
            "to": to_str,
            "frequency": freq,
            "ingest": ingest,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "truncated": truncated,
        })

    @staticmethod
    def _build_columns(active_channels):
        cols = [
            {"key": "ts", "title": "Thời gian", "width": 150, "group": None, "sub": None},
            {"key": "ingest", "title": "Nguồn", "width": 70, "group": None, "sub": None},
        ]
        # Mỗi sensor → 2 cột con (raw + real) với group là tên sensor
        for (ch_type, ch_code) in sorted(active_channels.keys()):
            label = active_channels[(ch_type, ch_code)]
            cols.append({
                "key": f"{ch_type}__{ch_code}__raw",
                "title": "raw", "width": 100,
                "group": label, "sub": "raw",
            })
            cols.append({
                "key": f"{ch_type}__{ch_code}__real",
                "title": "real", "width": 100,
                "group": label, "sub": "real",
            })
        return cols

    @staticmethod
    def _fmt_num(v):
        if v is None:
            return ""
        try:
            f = float(v)
            if f == int(f):
                return int(f)
            return round(f, 4)
        except (TypeError, ValueError):
            return str(v)
