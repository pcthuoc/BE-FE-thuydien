"""
chart_api.py — API endpoint cung cấp time-series data cho biểu đồ dashboard.

GET /api/chart/series/
  ?codes=Q_vao,Z_ho,Q_phat
  &from=2026-04-20T00:00          (ISO, mặc định: now - 6h)
  &to=2026-04-20T12:00            (ISO, mặc định: now)
  &bucket=15                      (phút, tùy chọn — tự tính nếu bỏ qua)

Decimation logic (server-side):
  Δt ≤ 6h     → bucket = 15 min  (~24 điểm/series)
  Δt ≤ 24h    → bucket = 30 min  (~48 điểm)
  Δt ≤ 3 ngày → bucket = 60 min  (~72 điểm)
  Δt ≤ 7 ngày → bucket = 120 min (~84 điểm)
  Δt > 7 ngày → bucket = 240 min

Mỗi bucket lấy giá trị CUỐI CÙNG (max measured_at) trong khoảng, phản
ánh đúng đo lường thực của cảm biến thay vì giá trị trung bình.

Response:
{
  "from": "2026-04-20T00:00:00",
  "to":   "2026-04-20T12:00:00",
  "bucket_minutes": 15,
  "series": {
    "Q_vao": [
      {"t": 1745107200000, "v": 1.503},
      ...
    ],
    "Z_ho": [...]
  }
}
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from django.db import connection
from django.http import JsonResponse
from django.utils import timezone as tz
from django.views import View

from ..models.calculated import CalculatedValue, CalculatedReading


def _auto_bucket(delta: timedelta, min_minutes: int = 1) -> int:
    """Trả về bucket = chu kỳ engine (raw data, không decimation).
    
    Phân dãi lớn hơn 7 ngày mới decimation để tránh quá nhiều điểm.
    """
    hours = delta.total_seconds() / 3600
    if hours <= 168:  # ≤ 7 ngày → raw, không decimation
        return min_minutes
    # > 7 ngày: gộp sướt để trợ bộ tải
    if hours <= 720:   # ≤ 30 ngày
        return max(min_minutes, 60)
    return max(min_minutes, 240)


def _bucket_series(cv_id: int, dt_from: datetime, dt_to: datetime, bucket_min: int) -> list:
    """
    Truy vấn SQLite: chia timeline thành các bucket bucket_min phút,
    lấy giá trị CUỐI CÙNG trong mỗi bucket.

    Trả về list[{"t": epoch_ms, "v": float}] đã sắp xếp tăng dần.
    """
    # SQLite: tính bucket bằng cách floor(epoch / bucket_seconds) * bucket_seconds
    bucket_sec = bucket_min * 60

    sql = """
        SELECT
            (FLOOR(UNIX_TIMESTAMP(measured_at) / %s) * %s) AS bucket_ts,
            result_value
        FROM station_calculatedreading
        WHERE calculated_value_id = %s
          AND measured_at >= %s
          AND measured_at <  %s
        ORDER BY measured_at
    """

    # Lấy tất cả rows rồi group ở Python (SQLite không hỗ trợ LAST() natively)
    rows: list[tuple] = []
    with connection.cursor() as cur:
        cur.execute(sql, [
            bucket_sec,
            bucket_sec,
            cv_id,
            dt_from.strftime('%Y-%m-%d %H:%M:%S'),
            dt_to.strftime('%Y-%m-%d %H:%M:%S'),
        ])
        rows = cur.fetchall()

    # Group by bucket_ts, giữ giá trị cuối (rows đã ORDER BY measured_at)
    buckets: dict[int, float] = {}
    for bucket_ts, value in rows:
        buckets[int(bucket_ts)] = float(value)

    # Sắp xếp và đổi sang epoch milliseconds cho JS
    return [
        {'t': bucket_ts * 1000, 'v': round(val, 6)}
        for bucket_ts, val in sorted(buckets.items())
    ]


class ChartSeriesApiView(View):
    """
    API trả về time-series đã decimated cho biểu đồ dashboard.
    Yêu cầu đăng nhập (kiểm tra session).
    """

    def get(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        # ── Parse params ────────────────────────────────────────────────
        codes_raw = request.GET.get('codes', '')
        codes = [c.strip() for c in codes_raw.split(',') if c.strip()]
        if not codes:
            return JsonResponse({'error': 'codes param required'}, status=400)

        now = tz.now()

        try:
            dt_from_raw = request.GET.get('from')
            dt_to_raw = request.GET.get('to')
            dt_from = (
                datetime.fromisoformat(dt_from_raw).replace(tzinfo=timezone.utc)
                if dt_from_raw else now - timedelta(hours=6)
            )
            dt_to = (
                datetime.fromisoformat(dt_to_raw).replace(tzinfo=timezone.utc)
                if dt_to_raw else now
            )
        except ValueError:
            return JsonResponse({'error': 'Invalid from/to format. Use ISO 8601.'}, status=400)

        if dt_from >= dt_to:
            return JsonResponse({'error': 'from must be before to'}, status=400)

        delta = dt_to - dt_from

        # Đọc chu kỳ tính toán thực tế từ SiteProfile
        calc_interval = 15  # fallback
        try:
            from django.contrib.sites.models import Site
            from ..models.site_settings import SiteProfile
            profile = SiteProfile.objects.get(site=Site.objects.get_current())
            calc_interval = profile.calc_interval_minutes
        except Exception:
            pass

        try:
            bucket_min = int(request.GET.get('bucket', 0)) or _auto_bucket(delta, calc_interval)
        except ValueError:
            bucket_min = _auto_bucket(delta, calc_interval)

        # Giới hạn an toàn: tối thiểu 1 phút, tối đa 1440 phút (1 ngày)
        bucket_min = max(1, min(bucket_min, 1440))

        # ── Fetch data ────────────────────────────────────────────────────
        cv_map = {
            cv.code: cv.id
            for cv in CalculatedValue.objects.filter(code__in=codes).only('id', 'code')
        }

        series_data: dict[str, list] = {}
        for code in codes:
            cv_id = cv_map.get(code)
            if cv_id is None:
                series_data[code] = []
                continue
            series_data[code] = _bucket_series(cv_id, dt_from, dt_to, bucket_min)

        return JsonResponse({
            'from': dt_from.strftime('%Y-%m-%dT%H:%M:%S'),
            'to': dt_to.strftime('%Y-%m-%dT%H:%M:%S'),
            'bucket_minutes': bucket_min,
            'series': series_data,
        })
