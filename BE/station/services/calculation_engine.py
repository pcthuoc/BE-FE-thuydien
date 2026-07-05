"""
calculation_engine.py — Engine tính toán CalculatedValue

Thứ tự tính (topo-sort):
  Tier 0: direct / interpolation 1D từ sensor
  Tier 1: interpolation phụ thuộc Tier 0
  Tier 2: formula (tổng 2 CV)
  Tier 3: balance + formula Q_haluu
  Tier 4: moving_avg

Cache 2 lớp:
  1. In-memory per-run:
       _sensor_cache   — latest SensorReading cho mỗi (station_id, ch_type, ch_code)
       _table_cache    — rows bảng nội suy {table_id: TableData}
  2. Redis (TTL 3600s):
       key: "itbl:{table_id}" — JSON rows bảng nội suy
       Invalidate bởi signal post_save InterpolationTable / InterpolationRow bulk
"""

import json
import logging
import math
from datetime import datetime, timedelta, timezone as dt_tz
from decimal import Decimal
from typing import NamedTuple, Optional

from django.core.cache import cache
from django.db import transaction

logger = logging.getLogger(__name__)

REDIS_TABLE_KEY = "itbl:{}"   # itbl:<table_id>
REDIS_TABLE_TTL = 3600        # 1 giờ


# ──────────────────────────────────────────────────────────
# Cấu trúc dữ liệu bảng nội suy đã load
# ──────────────────────────────────────────────────────────

class TableData(NamedTuple):
    is_2d: bool
    rows_1d: list   # [(x_float, z_float), ...]  sorted by x
    rows_2d: list   # [(x_float, y_float, z_float), ...]  sorted by x, y
    table_type: str = ''  # VD: 'FFZQ', 'ZAQ', 'HPQ', 'ZV'


# ──────────────────────────────────────────────────────────
# Helpers: floor thời gian
# ──────────────────────────────────────────────────────────

def floor_to_minutes(dt_: datetime, minutes: int) -> datetime:
    """Floor datetime xuống boundary của interval `minutes` (UTC)."""
    ts = int(dt_.timestamp())
    interval = minutes * 60
    floored = (ts // interval) * interval
    return datetime.fromtimestamp(floored, tz=dt_tz.utc)


# ──────────────────────────────────────────────────────────
# Redis helpers cho bảng nội suy
# ──────────────────────────────────────────────────────────

def _redis_load_table(table_id: int) -> Optional[TableData]:
    """Lấy TableData từ Redis. Trả None nếu cache miss hoặc lỗi."""
    try:
        raw = cache.get(REDIS_TABLE_KEY.format(table_id))
        if raw is None:
            return None
        d = json.loads(raw) if isinstance(raw, str) else raw
        return TableData(
            is_2d=d["is_2d"],
            rows_1d=[tuple(r) for r in d["rows_1d"]],
            rows_2d=[tuple(r) for r in d["rows_2d"]],
            table_type=d.get("table_type", ""),
        )
    except Exception:
        logger.warning("[Engine] Redis load table %d lỗi — fallback DB", table_id)
        return None


def _redis_save_table(table_id: int, data: TableData) -> None:
    """Lưu TableData vào Redis. Im lặng nếu lỗi."""
    try:
        payload = {
            "is_2d": data.is_2d,
            "rows_1d": list(data.rows_1d),
            "rows_2d": list(data.rows_2d),
            "table_type": data.table_type,
        }
        cache.set(REDIS_TABLE_KEY.format(table_id), json.dumps(payload), timeout=REDIS_TABLE_TTL)
    except Exception:
        logger.warning("[Engine] Redis save table %d lỗi — bỏ qua cache write", table_id)


def invalidate_table_cache(table_id: int) -> None:
    """Xoá Redis key của bảng nội suy — gọi từ signal."""
    try:
        cache.delete(REDIS_TABLE_KEY.format(table_id))
        logger.info("[Cache] Đã invalidate Redis key itbl:%d", table_id)
    except Exception:
        logger.warning("[Cache] Không thể invalidate Redis itbl:%d", table_id)


def _load_table_from_db(table_id: int) -> TableData:
    """Load toàn bộ rows của bảng từ DB, trả về TableData."""
    from station.models.interpolation import InterpolationRow, InterpolationTable

    tbl_type = InterpolationTable.objects.filter(id=table_id).values_list("table_type", flat=True).first() or ""

    rows = list(
        InterpolationRow.objects
        .filter(table_id=table_id)
        .order_by("x_value", "y_value")
        .values_list("x_value", "y_value", "z_value")
    )
    has_y = any(r[1] is not None for r in rows)
    if has_y:
        rows_with_y = [(float(r[0]), float(r[1]), float(r[2])) for r in rows if r[1] is not None]
        unique_x = {r[0] for r in rows_with_y}
        if len(unique_x) == 1:
            # x chỉ có 1 giá trị duy nhất (VD: h=0 trong bảng HPQ) →
            # thực chất là 1D trên trục y → tự động fallback về 1D
            logger.debug(
                "[Engine] Table %d: x chỉ có 1 giá trị (%s) → tự fallback 1D dùng y",
                table_id, next(iter(unique_x)),
            )
            rows_1d = sorted([(r[1], r[2]) for r in rows_with_y], key=lambda r: r[0])
            return TableData(is_2d=False, rows_1d=rows_1d, rows_2d=[], table_type=tbl_type)
        rows_2d = rows_with_y
        rows_1d = []
        return TableData(is_2d=True, rows_1d=rows_1d, rows_2d=rows_2d, table_type=tbl_type)
    else:
        rows_1d = sorted([(float(r[0]), float(r[2])) for r in rows], key=lambda r: r[0])
        return TableData(is_2d=False, rows_1d=rows_1d, rows_2d=[], table_type=tbl_type)


# ──────────────────────────────────────────────────────────
# Nội suy (nhận list thô, không nhận queryset)
# ──────────────────────────────────────────────────────────

def interpolate_1d(rows_1d: list, x_val: float) -> Optional[float]:
    """
    Linear interpolation 1D.
    rows_1d: list of (x_float, z_float) đã sắp xếp theo x.
    """
    if len(rows_1d) < 2:
        return None

    xs = [r[0] for r in rows_1d]
    zs = [r[1] for r in rows_1d]

    if x_val < xs[0] or x_val > xs[-1]:
        logger.warning("[Engine] 1D ngoài dải: x=%.4f range=[%.4f, %.4f]", x_val, xs[0], xs[-1])
        return None

    for i in range(len(xs) - 1):
        if xs[i] <= x_val <= xs[i + 1]:
            dx = xs[i + 1] - xs[i]
            if dx == 0:
                return zs[i]
            t = (x_val - xs[i]) / dx
            return zs[i] + t * (zs[i + 1] - zs[i])

    return zs[-1]


def interpolate_2d(rows_2d: list, x_val: float, y_val: float) -> Optional[float]:
    """
    Bilinear interpolation 2D.
    rows_2d: list of (x_float, y_float, z_float).
    """
    if not rows_2d:
        return None

    xs = sorted({r[0] for r in rows_2d})
    ys = sorted({r[1] for r in rows_2d})

    if x_val < xs[0] or x_val > xs[-1] or y_val < ys[0] or y_val > ys[-1]:
        logger.warning(
            "[Engine] 2D ngoài dải: x=%.4f [%.4f,%.4f]  y=%.4f [%.4f,%.4f]",
            x_val, xs[0], xs[-1], y_val, ys[0], ys[-1],
        )
        return None

    x0 = max(x for x in xs if x <= x_val)
    x1 = min(x for x in xs if x >= x_val)
    y0 = max(y for y in ys if y <= y_val)
    y1 = min(y for y in ys if y >= y_val)

    lookup = {(r[0], r[1]): r[2] for r in rows_2d}

    z00 = lookup.get((x0, y0))
    z01 = lookup.get((x0, y1))
    z10 = lookup.get((x1, y0))
    z11 = lookup.get((x1, y1))

    if None in (z00, z01, z10, z11):
        logger.warning(
            "[Engine] 2D thiếu góc: x=%.4f y=%.4f (x0=%.4f x1=%.4f y0=%.4f y1=%.4f)",
            x_val, y_val, x0, x1, y0, y1,
        )
        return None

    if x0 == x1 and y0 == y1:
        return z00
    if x0 == x1:
        t = (y_val - y0) / (y1 - y0) if y1 != y0 else 0.0
        return z00 + t * (z01 - z00)
    if y0 == y1:
        t = (x_val - x0) / (x1 - x0) if x1 != x0 else 0.0
        return z00 + t * (z10 - z00)

    tx = (x_val - x0) / (x1 - x0)
    ty = (y_val - y0) / (y1 - y0)
    return (
        z00 * (1 - tx) * (1 - ty)
        + z10 * tx * (1 - ty)
        + z01 * (1 - tx) * ty
        + z11 * tx * ty
    )


# ──────────────────────────────────────────────────────────
# Query helpers (DB thuần — wrapped bởi engine cache)
# ──────────────────────────────────────────────────────────

def _db_get_sensor_reading(sensor, before_dt: datetime) -> Optional[float]:
    from station.models.reading import SensorReading

    row = (
        SensorReading.objects
        .filter(
            station=sensor.station,
            channel_type=sensor.channel_type,
            channel_code=sensor.channel_code,
            measured_at__lte=before_dt,
            real_value__isnull=False,
        )
        .order_by("-measured_at")
        .values_list("real_value", flat=True)
        .first()
    )
    return float(row) if row is not None else None


def get_latest_calculated(
    cv_id: int,
    before_dt: datetime,
    batch_results: dict,
) -> Optional[float]:
    """
    Ưu tiên batch_results trước. Nếu không có mới truy vấn DB.
    Không cache vì batch_results thay đổi liên tục trong quá trình tính.
    """
    if cv_id in batch_results:
        return batch_results[cv_id]

    from station.models.calculated import CalculatedReading

    row = (
        CalculatedReading.objects
        .filter(calculated_value_id=cv_id, measured_at__lte=before_dt)
        .order_by("-measured_at")
        .values_list("result_value", flat=True)
        .first()
    )
    return float(row) if row is not None else None


def get_calculated_strictly_before(cv_id: int, before_dt: datetime) -> Optional[float]:
    """Lấy CalculatedReading mới nhất TRƯỚC ĐÚNG before_dt (dùng cho balance: V(t-1))."""
    from station.models.calculated import CalculatedReading

    row = (
        CalculatedReading.objects
        .filter(calculated_value_id=cv_id, measured_at__lt=before_dt)
        .order_by("-measured_at")
        .values_list("result_value", flat=True)
        .first()
    )
    return float(row) if row is not None else None


def get_calculated_at_target(cv_id: int, target_dt: datetime) -> Optional[float]:
    """
    Lấy CalculatedReading gần nhất tại hoặc trước target_dt.
    Dùng cho V(t-1) trong balance: target_dt = measured_at - delta_t.
    """
    from station.models.calculated import CalculatedReading

    row = (
        CalculatedReading.objects
        .filter(calculated_value_id=cv_id, measured_at__lte=target_dt)
        .order_by("-measured_at")
        .values_list("result_value", flat=True)
        .first()
    )
    return float(row) if row is not None else None


def get_last_positive_calculated(cv_id: int, before_dt: datetime) -> Optional[float]:
    """
    Lấy CalculatedReading kết quả dương gần nhất trước before_dt.
    Dùng cho negative_flow_handling = 'approximate'.
    """
    from station.models.calculated import CalculatedReading

    row = (
        CalculatedReading.objects
        .filter(
            calculated_value_id=cv_id,
            measured_at__lt=before_dt,
            result_value__gte=0,
        )
        .order_by("-measured_at")
        .values_list("result_value", flat=True)
        .first()
    )
    return float(row) if row is not None else None


# ──────────────────────────────────────────────────────────
# Topological sort
# ──────────────────────────────────────────────────────────

def topo_sort(cvs: list) -> list:
    """
    Sắp xếp CalculatedValue theo phụ thuộc:
      - source_calculated / secondary_calculated (FK)
      - balance formula: "Q_H1,Q_H2,Q_XTT_xa" — danh sách code CV đầu ra
    Phát hiện và bỏ qua vòng lặp phụ thuộc.
    """
    cv_map = {cv.id: cv for cv in cvs}
    code_map = {cv.code: cv for cv in cvs}
    result: list = []
    visited: set = set()
    in_stack: set = set()

    def visit(cv):
        if cv.id in in_stack:
            logger.warning("[Engine] Vòng lặp phụ thuộc tại cv=%s — bỏ qua", cv.code)
            return
        if cv.id in visited:
            return
        in_stack.add(cv.id)
        if cv.source_calculated_id and cv.source_calculated_id in cv_map:
            visit(cv_map[cv.source_calculated_id])
        if cv.secondary_calculated_id and cv.secondary_calculated_id in cv_map:
            visit(cv_map[cv.secondary_calculated_id])
        if cv.calc_method in ("balance", "sum") and cv.formula:
            for code in cv.formula.split(","):
                code = code.strip()
                if code and code in code_map:
                    visit(code_map[code])
        in_stack.discard(cv.id)
        visited.add(cv.id)
        result.append(cv)

    for cv in cvs:
        visit(cv)
    return result


# ──────────────────────────────────────────────────────────
# Engine chính
# ──────────────────────────────────────────────────────────

class CalculationEngine:
    """
    Engine tính toán tất cả CalculatedValue theo thứ tự phụ thuộc.

    Cache 2 lớp per-run:
      _sensor_cache: {(station_id, ch_type, ch_code): float|None}
          — prefetch tất cả sensor được dùng khi bắt đầu run()
          — Z_ho query 1 lần dù 4 CV cùng dùng
      _table_cache: {table_id: TableData}
          — lazy load qua Redis → DB, tái sử dụng trong toàn batch
          — bảng ZAQ 2D query 1 lần dù Q_XTT_xa và Q_XTT_tt cùng dùng

    Tham số:
        site_profile     — SiteProfile instance
        rainfall_only    — Chỉ tính CV nhóm mưa
        exclude_rainfall — Bỏ qua CV nhóm mưa
    """

    def __init__(
        self,
        site_profile,
        rainfall_only: bool = False,
        exclude_rainfall: bool = False,
    ):
        self.site_profile = site_profile
        self.rainfall_only = rainfall_only
        self.exclude_rainfall = exclude_rainfall

        # ── Cache per batch ──────────────────────────────
        self.batch_results: dict[int, float] = {}
        self._sensor_cache: dict[tuple, Optional[float]] = {}
        self._table_cache: dict[int, TableData] = {}
        self._code_to_id: dict[str, int] = {}

        self.stats = {"ok": 0, "skip": 0, "error": 0}

    # ── Public API ───────────────────────────────────────

    def run(self, measured_at: datetime) -> dict:
        from station.models.calculated import  CalculatedValue

        # Reset state
        self.batch_results = {}
        self._sensor_cache = {}
        self._table_cache = {}
        self.stats = {"ok": 0, "skip": 0, "error": 0}

        qs = CalculatedValue.objects.select_related(
            "source_sensor__station",
            "secondary_sensor__station",
            "interpolation_table",
            "source_calculated__source_sensor__station",
            "secondary_calculated",
        ).filter(is_active=True)

        if self.rainfall_only:
            qs = qs.filter(calc_group='rainfall')
        elif self.exclude_rainfall:
            qs = qs.exclude(calc_group='rainfall')

        cvs = list(qs)

        # Nạp code→id (balance formula lookup)
        self._code_to_id = dict(
            CalculatedValue.objects.filter(is_active=True).values_list("code", "id")
        )

        ordered = topo_sort(cvs)

        logger.info(
            "[Engine] Batch measured_at=%s | %d CVs | rainfall_only=%s exclude_rainfall=%s",
            measured_at.isoformat(), len(ordered), self.rainfall_only, self.exclude_rainfall,
        )

        for cv in ordered:
            try:
                self._compute_and_save(cv, measured_at)
            except Exception:
                logger.error("[Engine] EXCEPTION cv=%s", cv.code, exc_info=True)
                self.stats["error"] += 1

        logger.info(
            "[Engine] Done: ok=%d skip=%d error=%d",
            self.stats["ok"], self.stats["skip"], self.stats["error"],
        )
        return self.stats

    # ── Prefetch sensors ─────────────────────────────────

    def _prefetch_sensor_readings(self, cvs: list, measured_at: datetime) -> None:
        """
        Collect tất cả sensor unique được dùng trong batch → query DB 1 lần mỗi sensor.
        Z_ho chỉ query 1 lần dù 4 CV đều cần nó.
        """
        seen: set = set()
        for cv in cvs:
            for sensor in (cv.source_sensor, cv.secondary_sensor):
                if sensor and sensor.pk not in seen:
                    seen.add(sensor.pk)
                    key = (sensor.station_id, sensor.channel_type, sensor.channel_code)
                    if key not in self._sensor_cache:
                        self._sensor_cache[key] = _db_get_sensor_reading(sensor, measured_at)

        logger.debug(
            "[Engine] Prefetch %d unique sensor readings | measured_at=%s (tzinfo=%s)",
            len(seen), measured_at.isoformat(), measured_at.tzinfo,
        )
        none_count = sum(1 for v in self._sensor_cache.values() if v is None)
        if none_count:
            logger.warning(
                "[Engine] Prefetch xong: %d/%d sensor trả None",
                none_count, len(self._sensor_cache),
            )

    # ── Table cache (in-memory + Redis) ─────────────────

    def _get_table_data(self, table_id: int) -> TableData:
        """
        1. In-memory _table_cache (hit trong cùng batch)
        2. Redis (hit giữa các batch — TTL 3600s)
        3. Fallback load từ DB → write vào Redis
        """
        if table_id in self._table_cache:
            return self._table_cache[table_id]

        data = _redis_load_table(table_id)
        if data is None:
            data = _load_table_from_db(table_id)
            _redis_save_table(table_id, data)
            logger.debug("[Cache] Table %d: DB → Redis", table_id)
        else:
            logger.debug("[Cache] Table %d: Redis hit", table_id)

        self._table_cache[table_id] = data
        return data

    # ── Sensor reading cache lookup ──────────────────────

    def _get_sensor_val(self, sensor) -> Optional[float]:
        """Trả về last_real_value từ StationSensor snapshot (cập nhật khi MQTT gửi)."""
        # Refresh để lấy giá trị mới nhất (tránh cache ORM từ đầu batch)
        sensor.refresh_from_db(fields=["last_raw_value", "last_real_value", "last_measured_at"])
        if sensor.last_real_value is not None:
            return float(sensor.last_real_value)
        logger.warning(
            "[Engine] sensor id=%s (%s/%s/%s) last_real_value=None last_measured_at=%s"
            " — StationSensor chưa có snapshot (MQTT chưa gửi dữ liệu?)",
            sensor.pk, sensor.station_id, sensor.channel_type, sensor.channel_code,
            sensor.last_measured_at,
        )
        return None

    # ── Tính & lưu 1 CV ─────────────────────────────────

    def _compute_and_save(self, cv, measured_at: datetime):
        from station.models.calculated import CalculatedReading

        result, inp1, inp2 = self._compute(cv, measured_at)

        if result is None:
            self.stats["skip"] += 1
            return

        if math.isnan(result) or math.isinf(result):
            logger.warning("[Engine] NaN/Inf cv=%s — bỏ qua", cv.code)
            self.stats["skip"] += 1
            return

        result_d = Decimal(str(round(result, 6)))
        inp1_d = Decimal(str(round(inp1, 6))) if inp1 is not None else None
        inp2_d = Decimal(str(round(inp2, 6))) if inp2 is not None else None
        table_ver = cv.interpolation_table.version if cv.interpolation_table_id else ""

        with transaction.atomic():
            CalculatedReading.objects.update_or_create(
                calculated_value=cv,
                measured_at=measured_at,
                defaults={
                    "input_value_1": inp1_d,
                    "input_value_2": inp2_d,
                    "result_value": result_d,
                    "calc_method_snapshot": cv.calc_method,
                    "table_version_snapshot": table_ver,
                    "formula_snapshot": cv.formula or "",
                },
            )
            cv.__class__.objects.filter(pk=cv.pk).update(
                latest_value=result_d,
                latest_measured_at=measured_at,
            )

        self.batch_results[cv.id] = result
        self.stats["ok"] += 1
        logger.debug("[Engine] cv=%-15s  result=%.4f", cv.code, result)

        # ── Alert engine ──────────────────────────────────────────────
        try:
            from station.services.alert_engine import evaluate_rules_for_calc
            evaluate_rules_for_calc(cv, float(result_d))
        except Exception as _ae:
            logger.warning("[AlertEngine] cv=%s err=%s", cv.code, _ae)

    # ── Dispatcher ───────────────────────────────────────

    def _compute(self, cv, measured_at: datetime):
        dispatch = {
            "direct":         self._compute_direct,
            "interpolation":  self._compute_interpolation,
            "formula":        self._compute_formula,
            "balance":        self._compute_balance,
            "moving_avg":     self._compute_moving_avg,
            "sum":            self._compute_sum,
            "rainfall_delta": self._compute_rainfall_delta,
            "rainfall_avg":   self._compute_rainfall_avg,
        }
        fn = dispatch.get(cv.calc_method)
        if fn is None:
            logger.warning("[Engine] Không rõ calc_method=%s cv=%s", cv.calc_method, cv.code)
            return None, None, None
        return fn(cv, measured_at)

    # ── Direct ──────────────────────────────────────────

    def _compute_direct(self, cv, measured_at):
        if not cv.source_sensor_id:
            logger.warning("[Engine] SKIP direct cv=%s: chưa gán source_sensor", cv.code)
            return None, None, None

        val = self._get_sensor_val(cv.source_sensor)
        if val is None:
            s = cv.source_sensor
            logger.warning(
                "[Engine] SKIP direct cv=%s: sensor id=%s (%s/%s/%s) last_real_value=None",
                cv.code, s.pk, s.station_id, s.channel_type, s.channel_code,
            )
            return None, None, None

        return val, val, None

    # ── Interpolation ────────────────────────────────────

    def _compute_interpolation(self, cv, measured_at):
        if not cv.interpolation_table_id:
            logger.warning("[Engine] SKIP interp cv=%s: chưa gán interpolation_table", cv.code)
            return None, None, None

        x_val = self._resolve_x(cv, measured_at)
        if x_val is None:
            if cv.source_sensor_id:
                s = cv.source_sensor
                logger.warning(
                    "[Engine] SKIP interp cv=%s: x=None | source_sensor id=%s (%s/%s/%s)"
                    " last_real_value=%s last_measured_at=%s",
                    cv.code, s.pk, s.station_id, s.channel_type, s.channel_code,
                    s.last_real_value, s.last_measured_at,
                )
            elif cv.source_calculated_id:
                logger.warning(
                    "[Engine] SKIP interp cv=%s: x=None | source_calculated id=%s chưa có kết quả",
                    cv.code, cv.source_calculated_id,
                )
            else:
                logger.warning(
                    "[Engine] SKIP interp cv=%s: x=None | chưa gán source_sensor lẫn source_calculated",
                    cv.code,
                )
            return None, None, None

        # Dùng table cache (in-memory → Redis → DB)
        table_data = self._get_table_data(cv.interpolation_table_id)

        if table_data.is_2d:
            y_val = self._resolve_y(cv, measured_at)
            if y_val is None:
                logger.warning("[Engine] SKIP interp 2D cv=%s: không lấy được y", cv.code)
                return None, None, None
            result = interpolate_2d(table_data.rows_2d, x_val, y_val)
            return result, x_val, y_val
        else:
            result = interpolate_1d(table_data.rows_1d, x_val)
            # FFZQ (tràn tự do): khi Z < ngưỡng tràn (x < x_min) thì Q = 0, không phải lỗi
            if result is None and table_data.table_type == 'FFZQ' and table_data.rows_1d:
                x_min = table_data.rows_1d[0][0]
                if x_val < x_min:
                    logger.debug(
                        "[Engine] FFZQ cv=%s: x=%.4f < ngưỡng tràn %.4f → Q=0",
                        cv.code, x_val, x_min,
                    )
                    result = 0.0
            return result, x_val, None

    # ── Formula (v1 + v2) ────────────────────────────────

    def _compute_formula(self, cv, measured_at):
        if not cv.source_calculated_id:
            logger.warning("[Engine] SKIP formula cv=%s: chưa gán source_calculated", cv.code)
            return None, None, None

        v1 = get_latest_calculated(cv.source_calculated_id, measured_at, self.batch_results)
        if v1 is None:
            logger.warning("[Engine] SKIP formula cv=%s: source_calculated chưa có kết quả", cv.code)
            return None, None, None

        v2 = None
        if cv.secondary_calculated_id:
            v2 = get_latest_calculated(cv.secondary_calculated_id, measured_at, self.batch_results)
            if v2 is None:
                logger.warning("[Engine] SKIP formula cv=%s: secondary_calculated chưa có kết quả", cv.code)
                return None, None, None

        result = (v1 + v2) if v2 is not None else v1
        return result, v1, v2

    # ── Balance ──────────────────────────────────────────

    def _compute_balance(self, cv, measured_at):
        """
        Q_vao = (V(t) - V(t-1)) / Δt + Q_out

        source_calculated → V_ho
        formula           → "Q_H1,Q_H2,Q_XTT_xa" (danh sách code CV cộng làm Q_out)
                             Fallback: secondary_calculated (1 CV)
        """
        if not cv.source_calculated_id:
            logger.warning("[Engine] SKIP balance cv=%s: chưa gán source_calculated (V_ho)", cv.code)
            return None, None, None

        v_t = get_latest_calculated(cv.source_calculated_id, measured_at, self.batch_results)
        if v_t is None:
            logger.warning("[Engine] SKIP balance cv=%s: V_ho(t) chưa có", cv.code)
            return None, None, None

        delta_t = float(self.site_profile.delta_t_seconds)
        if delta_t <= 0:
            logger.error("[Engine] SKIP balance cv=%s: delta_t_seconds <= 0", cv.code)
            return None, None, None

        target_t1 = measured_at - timedelta(seconds=int(delta_t))
        v_t1 = get_calculated_at_target(cv.source_calculated_id, target_t1)
        if v_t1 is None:
            # Fallback: lấy V_ho gần nhất trước measured_at, dùng Δt thực tế (lần đầu khởi động)
            from station.models.calculated import CalculatedReading
            fallback = (
                CalculatedReading.objects
                .filter(calculated_value_id=cv.source_calculated_id, measured_at__lt=measured_at)
                .order_by("-measured_at")
                .values_list("result_value", "measured_at")
                .first()
            )
            if fallback is None:
                logger.info(
                    "[Engine] SKIP balance cv=%s: V_ho(t-1) chưa có (lần đầu thực sự)",
                    cv.code,
                )
                return None, None, None
            v_t1 = float(fallback[0])
            delta_t = (measured_at - fallback[1]).total_seconds()
            if delta_t <= 0:
                logger.warning("[Engine] SKIP balance cv=%s: Δt thực tế <= 0", cv.code)
                return None, None, None
            logger.info(
                "[Engine] balance cv=%s: dùng V_ho gần nhất (lần đầu), Δt thực tế=%.0fs",
                cv.code, delta_t,
            )
        # Q_out
        if cv.formula:
            q_out = self._sum_cvs_by_code(
                [c.strip() for c in cv.formula.split(",") if c.strip()],
                measured_at, cv_label=cv.code,
            )
            if q_out is None:
                return None, None, None
        elif cv.secondary_calculated_id:
            q_out = get_latest_calculated(cv.secondary_calculated_id, measured_at, self.batch_results)
            if q_out is None:
                logger.warning("[Engine] SKIP balance cv=%s: secondary_calculated chưa có", cv.code)
                return None, None, None
        else:
            q_out = 0.0

        result = (v_t - v_t1) / delta_t + q_out

        if result < 0:
            handling = self.site_profile.negative_flow_handling
            if handling == "zero":
                result = 0.0
            elif handling == "approximate":
                approx = get_last_positive_calculated(cv.id, measured_at)
                result = approx if approx is not None else 0.0

        return result, v_t, v_t1

    def _sum_cvs_by_code(self, codes: list, measured_at: datetime, cv_label: str = "") -> Optional[float]:
        total = 0.0
        for code in codes:
            cv_id = self._code_to_id.get(code)
            if cv_id is None:
                logger.warning("[Engine] balance cv=%s: code '%s' không tồn tại", cv_label, code)
                return None
            val = get_latest_calculated(cv_id, measured_at, self.batch_results)
            if val is None:
                logger.warning("[Engine] balance cv=%s: '%s' chưa có kết quả", cv_label, code)
                return None
            total += val
        return total

    # ── Sum (tổng N CV) ─────────────────────────────────

    def _compute_sum(self, cv, measured_at):
        """
        Tổng tự do N giá trị tính toán:
          formula = "Q_H1,Q_H2,Q_H3,..."  (code các CV cách nhau bằng dấu phẩy)
        Không cần source_calculated / secondary_calculated.
        """
        if not cv.formula:
            logger.warning("[Engine] SKIP sum cv=%s: formula trống (chưa nhập danh sách CV)", cv.code)
            return None, None, None

        codes = [c.strip() for c in cv.formula.split(",") if c.strip()]
        if not codes:
            logger.warning("[Engine] SKIP sum cv=%s: formula không có code nào hợp lệ", cv.code)
            return None, None, None

        total = 0.0
        first_val = None
        counted = 0
        for code in codes:
            cv_id = self._code_to_id.get(code)
            if cv_id is None:
                logger.warning("[Engine] sum cv=%s: code '%s' không tồn tại — bỏ qua", cv.code, code)
                continue
            val = get_latest_calculated(cv_id, measured_at, self.batch_results)
            if val is None:
                logger.warning("[Engine] sum cv=%s: '%s' chưa có kết quả — bỏ qua", cv.code, code)
                continue
            if first_val is None:
                first_val = val
            total += val
            counted += 1

        if counted == 0:
            logger.warning("[Engine] SKIP sum cv=%s: không có code nào trả được kết quả", cv.code)
            return None, None, None

        return total, first_val, None

    # ── Rainfall delta (T - T-1, clamp >= 0) ────────────

    def _compute_rainfall_delta(self, cv, measured_at):
        """
        Lượng mưa chu kỳ = source_calculated(T) − source_calculated(T−1).

        - source_calculated: CV tổng tích lũy (vd Mua_tong)
        - T-1 = measured_at - rainfall_interval (mặc định 15 phút)
        - Nếu kết quả < 0 (do sensor reset 0h) → trả 0 thay vì giá trị âm
        - Nếu T-1 không có dữ liệu (lần đầu / sau reset) → trả 0
        """
        if not cv.source_calculated_id:
            logger.warning("[Engine] SKIP rainfall_delta cv=%s: chưa gán source_calculated", cv.code)
            return None, None, None

        # Bỏ qua nếu trạm nguồn đang offline
        src_cv = cv.source_calculated
        if src_cv and src_cv.source_sensor_id:
            station = src_cv.source_sensor.station
            if not station.is_online():
                logger.info(
                    "[Engine] SKIP rainfall_delta cv=%s: trạm %s offline",
                    cv.code, station.device_id,
                )
                return None, None, None

        # T
        v_t = get_latest_calculated(cv.source_calculated_id, measured_at, self.batch_results)
        if v_t is None:
            logger.warning("[Engine] SKIP rainfall_delta cv=%s: source_calculated(T) chưa có", cv.code)
            return None, None, None

        # T-1: bước 15 phút (cố định cho rainfall task)
        target_t1 = measured_at - timedelta(minutes=15)
        v_t1 = get_calculated_at_target(cv.source_calculated_id, target_t1)

        if v_t1 is None:
            # Lần đầu hoặc sau reset → lượng mưa chu kỳ = 0
            logger.info(
                "[Engine] rainfall_delta cv=%s: T-1 chưa có tại %s → trả 0",
                cv.code, target_t1.isoformat(),
            )
            return 0.0, v_t, None

        delta = v_t - v_t1

        # Clamp âm về 0 (xử lý cross-midnight reset của sensor tích lũy)
        if delta < 0:
            logger.info(
                "[Engine] rainfall_delta cv=%s: delta=%.3f < 0 (sensor reset?) → 0",
                cv.code, delta,
            )
            delta = 0.0

        return delta, v_t, v_t1

    # ── Rainfall avg (trung bình N trạm) ──────────────────

    def _compute_rainfall_avg(self, cv, measured_at):
        """
        Mưa lưu vực = trung bình lượng mưa 15 phút của N trạm (bỏ qua trạm offline).

        formula = "Mua_1,Mua_2,...,Mua_N"  (CV tích lũy từng trạm)
        Tự tính delta = Mua_i(T) - Mua_i(T-15min) cho từng trạm.
        Clamp âm về 0 (sensor reset 0h).
        Khi tất cả offline → None.
        """
        if not cv.formula:
            logger.warning("[Engine] SKIP rainfall_avg cv=%s: formula trống", cv.code)
            return None, None, None

        codes = [c.strip() for c in cv.formula.split(",") if c.strip()]
        if not codes:
            logger.warning("[Engine] SKIP rainfall_avg cv=%s: formula không có code", cv.code)
            return None, None, None

        target_t1 = measured_at - timedelta(minutes=15)
        total = 0.0
        counted = 0
        first_delta = None

        for code in codes:
            cv_id = self._code_to_id.get(code)
            if cv_id is None:
                logger.warning("[Engine] rainfall_avg cv=%s: '%s' không tồn tại", cv.code, code)
                continue

            v_t = get_latest_calculated(cv_id, measured_at, self.batch_results)
            if v_t is None:
                continue  # trạm offline, bỏ qua

            v_t1 = get_calculated_at_target(cv_id, target_t1)
            delta = max(0.0, v_t - v_t1) if v_t1 is not None else 0.0

            if first_delta is None:
                first_delta = delta
            total += delta
            counted += 1

        if counted == 0:
            logger.warning("[Engine] SKIP rainfall_avg cv=%s: tất cả trạm offline", cv.code)
            return None, None, None

        logger.debug(
            "[Engine] rainfall_avg cv=%s: %d/%d trạm online, avg=%.3f",
            cv.code, counted, len(codes), total / counted,
        )
        return total / counted, first_delta, float(counted)

    # ── Moving avg ───────────────────────────────────────

    def _compute_moving_avg(self, cv, measured_at):
        if not cv.source_calculated_id:
            logger.warning("[Engine] SKIP moving_avg cv=%s: chưa gán source_calculated", cv.code)
            return None, None, None

        n = max(1, int(self.site_profile.moving_avg_points))

        from station.models.calculated import CalculatedReading

        vals = list(
            CalculatedReading.objects
            .filter(calculated_value_id=cv.source_calculated_id, measured_at__lte=measured_at)
            .order_by("-measured_at")
            .values_list("result_value", flat=True)[:n]
        )

        if not vals:
            logger.warning("[Engine] SKIP moving_avg cv=%s: không có dữ liệu", cv.code)
            return None, None, None

        vals_f = [float(v) for v in vals]
        result = sum(vals_f) / len(vals_f)
        return result, vals_f[0], None

    # ── Resolve input helpers ────────────────────────────

    def _resolve_x(self, cv, measured_at) -> Optional[float]:
        """X: ưu tiên source_sensor (từ cache), fallback source_calculated."""
        if cv.source_sensor_id:
            return self._get_sensor_val(cv.source_sensor)
        if cv.source_calculated_id:
            return get_latest_calculated(cv.source_calculated_id, measured_at, self.batch_results)
        return None

    def _resolve_y(self, cv, measured_at) -> Optional[float]:
        """Y: ưu tiên secondary_sensor (từ cache), fallback secondary_calculated."""
        if cv.secondary_sensor_id:
            return self._get_sensor_val(cv.secondary_sensor)
        if cv.secondary_calculated_id:
            return get_latest_calculated(cv.secondary_calculated_id, measured_at, self.batch_results)
        return None
