"""
report_api.py — API cung cấp dữ liệu báo cáo pháp lý.

GET /api/reports/data/
  ?type=nsmo_vanhanh
  &from=2026-04-19        (YYYY-MM-DD, UTC+7)
  &to=2026-04-20          (YYYY-MM-DD, UTC+7, inclusive)

Response:
{
  "sheets": [
    {
      "name": "2026-04-19",
      "rows": [
        {
          "Ngay": "2026-04-19", "Gio": 0,
          "MucNuocHo": 960.97, "LuuLuongDenHo": 2.40,
          "TongLuuLuongXa": 0.50, "LuuLuongQuaNhaMay": 0.00,
          "LuuLuongQuaCuaTran": 0.50, "SoGioPhatDien": 0.00,
          "GhiChu": ""
        },
        ...
      ],
      "avg_row": {
        "MucNuocHo": 961.10, "LuuLuongDenHo": 1.52, ...
      }
    },
    ...
  ]
}

Logic tính toán (NSMO vận hành):
  - MucNuocHo        ← avg(Z_ho)          trong giờ
  - LuuLuongDenHo    ← avg(Q_vao_ho)      trong giờ
  - LuuLuongQuaNhaMay← avg(Q_H1 + Q_H2)   trong giờ
  - LuuLuongQuaCuaTran← avg(Q_tran_td)    trong giờ
  - TongLuuLuongXa   = LuuLuongQuaNhaMay + LuuLuongQuaCuaTran
  - SoGioPhatDien    = 1 nếu avg(Q_H1+Q_H2) > 0 trong giờ, else 0
  TB row             = avg của cột số (SoGioPhatDien = sum)
"""
from __future__ import annotations

import json
from datetime import date, timedelta, datetime
from decimal import Decimal

import pytz
from django.db import connection
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from ..models.calculated import CalculatedValue, CalculatedReading

VN_TZ = pytz.timezone("Asia/Ho_Chi_Minh")

# ── CV code mapping per report type ──────────────────────────────
NSMO_VANHANH_CODES = {
    "Z_ho":      "MucNuocHo",
    "Q_vao_ho":  "LuuLuongDenHo",
    "Q_H1":      "_Q_H1",          # internal
    "Q_H2":      "_Q_H2",          # internal
    "Q_tran_td": "LuuLuongQuaCuaTran",
}


def _date_range(from_str: str, to_str: str) -> list[date]:
    """Trả list các ngày từ from đến to (inclusive)."""
    try:
        d_from = date.fromisoformat(from_str)
        d_to   = date.fromisoformat(to_str)
    except (ValueError, TypeError):
        return []
    days = []
    cur = d_from
    while cur <= d_to:
        days.append(cur)
        cur += timedelta(days=1)
    return days[:31]   # max 31 ngày


def _build_nsmo_vanhanh(days: list[date]) -> list[dict]:
    """
    Tính dữ liệu NSMO vận hành: mỗi ngày là 1 sheet, mỗi giờ là 1 row.
    """
    # Collect tất cả CV cần thiết
    needed_codes = list(NSMO_VANHANH_CODES.keys())
    cv_map: dict[str, int] = {}   # code → pk
    for cv in CalculatedValue.objects.filter(code__in=needed_codes).values("id", "code"):
        cv_map[cv["code"]] = cv["id"]

    sheets = []

    for day in days:
        day_str = day.isoformat()
        # Thời gian UTC tương ứng với 00:00–23:59 UTC+7
        dt_start = VN_TZ.localize(datetime(day.year, day.month, day.day, 0, 0, 0))
        dt_end   = VN_TZ.localize(datetime(day.year, day.month, day.day, 23, 59, 59))
        dt_start_utc = dt_start.astimezone(pytz.utc)
        dt_end_utc   = dt_end.astimezone(pytz.utc)

        # Query tất cả readings của ngày này
        readings = (
            CalculatedReading.objects
            .filter(
                calculated_value_id__in=list(cv_map.values()),
                measured_at__gte=dt_start_utc,
                measured_at__lte=dt_end_utc,
            )
            .values("calculated_value_id", "measured_at", "result_value")
            .order_by("measured_at")
        )

        # Tổ chức theo (cv_id → hour → [values])
        id_to_code = {v: k for k, v in cv_map.items()}
        hour_data: dict[int, dict[str, list[float]]] = {h: {} for h in range(24)}

        for r in readings:
            # Chuyển measured_at về UTC+7 để lấy giờ đúng
            mt_vn = r["measured_at"].astimezone(VN_TZ)
            hour = mt_vn.hour
            code = id_to_code.get(r["calculated_value_id"])
            if code is None:
                continue
            val = float(r["result_value"])
            hour_data[hour].setdefault(code, []).append(val)

        def avg(lst):
            return round(sum(lst) / len(lst), 2) if lst else 0.0

        rows = []
        for h in range(24):
            hd = hour_data[h]
            z_ho   = avg(hd.get("Z_ho", []))
            q_vao  = avg(hd.get("Q_vao_ho", []))
            q_h1   = avg(hd.get("Q_H1", []))
            q_h2   = avg(hd.get("Q_H2", []))
            q_tran = avg(hd.get("Q_tran_td", []))
            q_nhamay = round(q_h1 + q_h2, 2)
            q_xa     = round(q_nhamay + q_tran, 2)
            gio_phat = 1.0 if q_nhamay > 0 else 0.0

            rows.append({
                "Ngay":                day_str,
                "Gio":                 h,
                "MucNuocHo":           z_ho,
                "LuuLuongDenHo":       q_vao,
                "TongLuuLuongXa":      q_xa,
                "LuuLuongQuaNhaMay":   q_nhamay,
                "LuuLuongQuaCuaTran":  q_tran,
                "SoGioPhatDien":       gio_phat,
                "GhiChu":              "",
            })

        # TB row — avg numeric cols, SoGioPhatDien = tổng
        numeric_cols = ["MucNuocHo", "LuuLuongDenHo", "TongLuuLuongXa",
                        "LuuLuongQuaNhaMay", "LuuLuongQuaCuaTran"]
        avg_row: dict = {}
        for col in numeric_cols:
            vals = [r[col] for r in rows if r[col] is not None]
            avg_row[col] = round(sum(vals) / len(vals), 2) if vals else 0.0
        avg_row["SoGioPhatDien"] = round(sum(r["SoGioPhatDien"] for r in rows), 2)

        sheets.append({"name": day_str, "rows": rows, "avg_row": avg_row})

    return sheets


# ── nsmo_phatdien ─────────────────────────────────────────────────
NSMO_PHATDIEN_CODES = [
    "Z_ho", "Z_ho_dubao", "Z_haluu", "Z_haluu_dubao",
    "V_ho", "V_haluu",
    "Q_vao_ho", "Q_vao_tbt", "Q_vao_dubao",
    "Q_haluu", "Q_haluu_dubao",
    "Q_H1", "Q_H2", "Q_phat", "Q_xa",
    "Q_XTT_tt", "Q_XTT_xa", "Q_tran_td",
    "A_XTT_tt", "A_XTT_xa",
    "Mua_1",
]

INTERVAL_MINUTES = {
    "5m": 5, "15m": 15, "30m": 30,
    "1h": 60, "3h": 180, "1d": 1440,
}


def _parse_interval(interval_str: str) -> int:
    return INTERVAL_MINUTES.get(interval_str, 60)


def _hhmm(total_minutes: int) -> str:
    total_minutes = min(total_minutes, 1440)
    if total_minutes == 1440:
        return "24:00"
    return f"{total_minutes // 60:02d}:{total_minutes % 60:02d}"


def _build_nsmo_phatdien(day: date, interval_minutes: int) -> dict:
    """
    Tính dữ liệu NSMO phát điện cho 1 ngày, gộp theo interval_minutes.
    Trả về {"operation": [...], "h1": [...], "h2": [...]}.
    """
    cv_map: dict[str, int] = {}
    for cv in CalculatedValue.objects.filter(code__in=NSMO_PHATDIEN_CODES).values("id", "code"):
        cv_map[cv["code"]] = cv["id"]
    id_to_code = {v: k for k, v in cv_map.items()}

    dt_start = VN_TZ.localize(datetime(day.year, day.month, day.day, 0, 0, 0))
    dt_end   = VN_TZ.localize(datetime(day.year, day.month, day.day, 23, 59, 59))

    readings = (
        CalculatedReading.objects
        .filter(
            calculated_value_id__in=list(cv_map.values()),
            measured_at__gte=dt_start.astimezone(pytz.utc),
            measured_at__lte=dt_end.astimezone(pytz.utc),
        )
        .values("calculated_value_id", "measured_at", "result_value")
        .order_by("measured_at")
    )

    # Group by bucket = floor(minutes_since_midnight / interval_minutes)
    bucket_data: dict[int, dict[str, list[float]]] = {}
    bucket_last_z_ho: dict[int, float] = {}      # last Z_ho per bucket (readings ordered)

    for r in readings:
        mt_vn  = r["measured_at"].astimezone(VN_TZ)
        mins   = mt_vn.hour * 60 + mt_vn.minute
        bucket = mins // interval_minutes
        code   = id_to_code.get(r["calculated_value_id"])
        if code is None:
            continue
        val = float(r["result_value"])
        bucket_data.setdefault(bucket, {}).setdefault(code, []).append(val)
        if code == "Z_ho":
            bucket_last_z_ho[bucket] = val   # last value wins (sorted by measured_at)

    total_buckets = 1440 // interval_minutes

    def avg(lst: list) -> float | None:
        return round(sum(lst) / len(lst), 3) if lst else None

    def safe_add(*vals):
        nums = [v for v in vals if v is not None]
        return round(sum(nums), 3) if nums else None

    operation, h1, h2 = [], [], []

    for b in range(total_buckets):
        bd = bucket_data.get(b, {})

        # Bỏ qua bucket hoàn toàn trống (chưa có dữ liệu)
        if not bd:
            continue

        q_h1_avg  = avg(bd.get("Q_H1", []))
        q_h2_avg  = avg(bd.get("Q_H2", []))
        q_xtt_tt  = avg(bd.get("Q_XTT_tt", []))
        q_xtt_xa  = avg(bd.get("Q_XTT_xa", []))
        q_tran    = avg(bd.get("Q_tran_td", []))
        q_xa_db   = avg(bd.get("Q_xa", []))

        q_phat_calc = safe_add(q_h1_avg, q_h2_avg)
        qtt_calc    = safe_add(q_xtt_tt, q_xtt_xa, q_tran)
        # Ưu tiên Q_xa từ DB, fallback tính từ Q_H1+Q_H2+Q_tran_td
        q_xa_hc   = q_xa_db if q_xa_db is not None else safe_add(q_h1_avg, q_h2_avg, q_tran)

        start_m   = b * interval_minutes
        end_m     = (b + 1) * interval_minutes
        mn_cuoi   = bucket_last_z_ho.get(b)

        operation.append({
            "ThoiGian":  _hhmm(start_m),
            "LuongMua":  avg(bd.get("Mua_1", [])),
            "Qv_HC":     avg(bd.get("Q_vao_ho", [])),
            "Qv_tbt_HC": avg(bd.get("Q_vao_tbt", [])),
            "Qv_DB_HC":  avg(bd.get("Q_vao_dubao", [])),
            "Qv_HL":     avg(bd.get("Q_haluu", [])),
            "Qv_tbt_HL": None,
            "Qv_DB_HL":  avg(bd.get("Q_haluu_dubao", [])),
            "Z_HC":      avg(bd.get("Z_ho", [])),
            "Z_DB_HC":   avg(bd.get("Z_ho_dubao", [])),
            "V_HC":      avg(bd.get("V_ho", [])),
            "Z_HL":      avg(bd.get("Z_haluu", [])),
            "Z_DB_HL":   avg(bd.get("Z_haluu_dubao", [])),
            "V_HL":      avg(bd.get("V_haluu", [])),
            "H1":        None,
            "Q_H1":      q_h1_avg,
            "H2":        None,
            "Q_H2":      q_h2_avg,
            "A_XTT":     avg(bd.get("A_XTT_tt", [])),
            "Q_XTT":     q_xtt_tt,
            "Q_tran_td": q_tran,
            "QTT":       qtt_calc,
            "Q_phat":    q_phat_calc,
            "Q_xa_HC":   q_xa_hc,
            "Q_xa_HL":   None,
            "Q_ra_HC":   q_xa_hc,
            "Q_ra_HL":   None,
        })

        # H1/H2: chỉ thêm khi bucket có ít nhất Q_H1/Q_H2 hoặc Q_vao_ho
        if q_h1_avg is not None or avg(bd.get("Q_vao_ho", [])) is not None or mn_cuoi is not None:
            h1.append({
                "BatDau":   _hhmm(start_m),
                "KetThuc":  _hhmm(end_m),
                "ChuKy":    len(h1) + 1,
                "TThai_xa": None,
                "Qxa":      q_h1_avg,
                "Qve":      avg(bd.get("Q_vao_ho", [])),
                "Qmay":     q_h1_avg,
                "CS_thuc":  None,
                "CS_kha":   None,
                "MN_cuoi":  mn_cuoi,
            })

        if q_h2_avg is not None or avg(bd.get("Q_vao_ho", [])) is not None or mn_cuoi is not None:
            h2.append({
                "BatDau":   _hhmm(start_m),
                "KetThuc":  _hhmm(end_m),
                "ChuKy":    len(h2) + 1,
                "TThai_xa": None,
                "Qxa":      q_h2_avg,
                "Qve":      avg(bd.get("Q_vao_ho", [])),
                "Qmay":     q_h2_avg,
                "CS_thuc":  None,
                "CS_kha":   None,
                "MN_cuoi":  mn_cuoi,
            })

    return {"operation": operation, "h1": h1, "h2": h2}


# ─────────────────────────────────────────────────────────────────
class ReportDataApiView(LoginRequiredMixin, View):
    """GET /api/reports/data/ — trả dữ liệu báo cáo dạng JSON cho Luckysheet."""

    def get(self, request):
        report_type = request.GET.get("type", "")

        # ── nsmo_phatdien: dùng date + interval (không phải range) ──
        if report_type == "nsmo_phatdien":
            date_str     = request.GET.get("date", "")
            interval_str = request.GET.get("interval", "1h")
            try:
                day = date.fromisoformat(date_str)
            except (ValueError, TypeError):
                return JsonResponse({"error": "Invalid or missing date."}, status=400)
            interval_minutes = _parse_interval(interval_str)
            data = _build_nsmo_phatdien(day, interval_minutes)
            return JsonResponse(data)

        # ── các loại BC khác: dùng from + to ──
        from_str = request.GET.get("from", "")
        to_str   = request.GET.get("to", "")

        days = _date_range(from_str, to_str)
        if not days:
            return JsonResponse({"error": "Invalid or missing date range."}, status=400)

        if report_type == "nsmo_vanhanh":
            sheets = _build_nsmo_vanhanh(days)
        else:
            # Các loại BC khác chưa có backend → trả empty rows giữ cột tiêu đề
            sheets = [{"name": d.isoformat(), "rows": [], "avg_row": {}} for d in days]

        return JsonResponse({"sheets": sheets})


# ─────────────────────────────────────────────────────────────────
class SensorSeriesApiView(LoginRequiredMixin, View):
    """
    GET /api/reports/sensor-series/
      ?from=2026-04-19     (YYYY-MM-DD, UTC+7)
      &to=2026-04-20       (YYYY-MM-DD, UTC+7, inclusive)
      &interval=60         (phút: 5,15,30,60,180,720,1440)
      &codes=Z_ho,Q_vao_ho (CSV list)
      &avg=1               (0: giá trị cuối; 1: giá trị trung bình)
      &page=1
      &page_size=50

    Response:
    {
      "cols": ["Z_ho", "Q_vao_ho"],
      "rows": [{"t": "19/04/2026 00:00", "Z_ho": 961.2, "Q_vao_ho": 2.5}, ...],
      "page": 1, "page_size": 50, "total": 288, "pages": 6
    }
    """

    def get(self, request):
        from_str = request.GET.get('from', '')
        to_str = request.GET.get('to', '')
        days = _date_range(from_str, to_str)
        if not days:
            return JsonResponse({'error': 'Invalid or missing from/to'}, status=400)

        codes_raw = request.GET.get('codes', '')
        codes = [c.strip() for c in codes_raw.split(',') if c.strip()]
        if not codes:
            return JsonResponse({'error': 'codes param required'}, status=400)

        try:
            interval = int(request.GET.get('interval', 60))
            interval = max(1, min(interval, 1440))
        except (ValueError, TypeError):
            interval = 60

        use_avg = request.GET.get('avg', '0') in ('1', 'true', 'yes')

        try:
            page = max(1, int(request.GET.get('page', 1)))
        except (ValueError, TypeError):
            page = 1

        try:
            page_size = max(10, min(int(request.GET.get('page_size', 50)), 500))
        except (ValueError, TypeError):
            page_size = 50

        d_from = days[0]
        d_to = days[-1]
        dt_start = VN_TZ.localize(datetime(d_from.year, d_from.month, d_from.day, 0, 0, 0))
        dt_end = VN_TZ.localize(datetime(d_to.year, d_to.month, d_to.day, 23, 59, 59))
        dt_start_utc = dt_start.astimezone(pytz.utc)
        dt_end_utc = dt_end.astimezone(pytz.utc)

        cv_map: dict[str, int] = {}
        for cv in CalculatedValue.objects.filter(code__in=codes).values('id', 'code'):
            cv_map[cv['code']] = cv['id']

        bucket_sec = interval * 60
        dt_start_str = dt_start_utc.strftime('%Y-%m-%d %H:%M:%S')
        dt_end_str = dt_end_utc.strftime('%Y-%m-%d %H:%M:%S')

        # Fetch data per code
        code_data: dict[str, dict[int, float]] = {}
        for code in codes:
            cv_id = cv_map.get(code)
            if cv_id is None:
                code_data[code] = {}
                continue

            with connection.cursor() as cur:
                if use_avg:
                    sql = """
                        SELECT
                            (CAST(strftime('%%s', measured_at) AS INTEGER) / %s) * %s AS bts,
                            AVG(result_value)
                        FROM station_calculatedreading
                        WHERE calculated_value_id = %s
                          AND measured_at >= %s
                          AND measured_at < %s
                        GROUP BY 1
                        ORDER BY 1
                    """
                    cur.execute(sql, [bucket_sec, bucket_sec, cv_id, dt_start_str, dt_end_str])
                    rows = cur.fetchall()
                    code_data[code] = {int(r[0]): round(float(r[1]), 4) for r in rows}
                else:
                    sql = """
                        SELECT
                            (CAST(strftime('%%s', measured_at) AS INTEGER) / %s) * %s AS bts,
                            result_value
                        FROM station_calculatedreading
                        WHERE calculated_value_id = %s
                          AND measured_at >= %s
                          AND measured_at < %s
                        ORDER BY measured_at
                    """
                    cur.execute(sql, [bucket_sec, bucket_sec, cv_id, dt_start_str, dt_end_str])
                    rows = cur.fetchall()
                    buckets: dict[int, float] = {}
                    for bts, val in rows:
                        buckets[int(bts)] = round(float(val), 4)
                    code_data[code] = buckets

        # Merge all timestamps
        all_ts: set[int] = set()
        for d in code_data.values():
            all_ts.update(d.keys())

        sorted_ts = sorted(all_ts)

        all_rows = []
        for bts in sorted_ts:
            dt_vn = datetime.utcfromtimestamp(bts).replace(tzinfo=pytz.utc).astimezone(VN_TZ)
            row: dict = {'t': dt_vn.strftime('%d/%m/%Y %H:%M')}
            for code in codes:
                v = code_data[code].get(bts)
                row[code] = v
            all_rows.append(row)

        total = len(all_rows)
        pages = max(1, (total + page_size - 1) // page_size)
        page = min(page, pages)
        start = (page - 1) * page_size
        page_rows = all_rows[start:start + page_size]

        return JsonResponse({
            'cols': codes,
            'rows': page_rows,
            'page': page,
            'page_size': page_size,
            'total': total,
            'pages': pages,
        })
