import logging
from datetime import datetime, timezone as dt_tz

from celery import shared_task

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════
# Task 1: Engine tính toán chính
# Lịch: mỗi N phút theo SiteProfile.calc_interval_minutes
# Beat schedule trong settings.py đặt mặc định 15 phút.
# Khi thay đổi calc_interval_minutes ở project-settings,
# cần cập nhật PeriodicTask tương ứng trong Django admin
# (Celery Beat > Periodic Tasks > run-calculation-engine).
# ══════════════════════════════════════════════════════════

@shared_task(
    bind=True,
    name="station.tasks.run_calculation_engine",
    max_retries=2,
    default_retry_delay=60,
)
def run_calculation_engine(self):
    """
    Chạy CalculationEngine cho tất cả CalculatedValue (trừ nhóm mưa).
    measured_at = floor(now, calc_interval_minutes).
    """
    from django.contrib.sites.models import Site
    from station.models.site_settings import SiteProfile
    from station.services.calculation_engine import CalculationEngine, floor_to_minutes

    try:
        site = Site.objects.get_current()
        profile = SiteProfile.objects.select_related().get(site=site)
    except SiteProfile.DoesNotExist:
        logger.error("[Engine Task] SiteProfile chưa tồn tại — bỏ qua")
        return

    interval = profile.calc_interval_minutes  # phút
    now = datetime.now(tz=dt_tz.utc)
    measured_at = floor_to_minutes(now, interval)

    logger.info(
        "[Engine Task] Chạy engine — interval=%dmin, measured_at=%s",
        interval, measured_at.isoformat(),
    )

    try:
        engine = CalculationEngine(profile, exclude_rainfall=True)
        stats = engine.run(measured_at)
        logger.info("[Engine Task] Xong: %s", stats)

        # Push realtime qua WebSocket nếu có kết quả
        if stats.get("ok", 0) > 0:
            _push_calculated_snapshot(measured_at)

        return stats
    except Exception as exc:
        logger.error("[Engine Task] Lỗi không mong đợi: %s", exc, exc_info=True)
        raise self.retry(exc=exc)


# ══════════════════════════════════════════════════════════
# Task 2: Tính toán cảm biến mưa
# Lịch: cố định 15 phút 1 lần (không phụ thuộc project-settings)
# ══════════════════════════════════════════════════════════

@shared_task(
    bind=True,
    name="station.tasks.run_rainfall_task",
    max_retries=2,
    default_retry_delay=60,
)
def run_rainfall_task(self):
    """
    Tính toán và lưu CalculatedReading cho các CV thuộc nhóm mưa
    (display_group chứa 'MƯA').
    measured_at = floor(now, 15 phút).
    Chạy độc lập với engine chính — cố định 15 phút/lần.
    """
    from django.contrib.sites.models import Site
    from station.models.site_settings import SiteProfile
    from station.services.calculation_engine import CalculationEngine, floor_to_minutes

    RAINFALL_INTERVAL_MIN = 15

    try:
        site = Site.objects.get_current()
        profile = SiteProfile.objects.get(site=site)
    except SiteProfile.DoesNotExist:
        logger.error("[Rainfall Task] SiteProfile chưa tồn tại — bỏ qua")
        return

    now = datetime.now(tz=dt_tz.utc)
    measured_at = floor_to_minutes(now, RAINFALL_INTERVAL_MIN)

    logger.info(
        "[Rainfall Task] Chạy task mưa — measured_at=%s",
        measured_at.isoformat(),
    )

    try:
        engine = CalculationEngine(profile, rainfall_only=True)
        stats = engine.run(measured_at)
        logger.info("[Rainfall Task] Xong: %s", stats)

        if stats.get("ok", 0) > 0:
            _push_calculated_snapshot(measured_at)

        return stats
    except Exception as exc:
        logger.error("[Rainfall Task] Lỗi không mong đợi: %s", exc, exc_info=True)
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def fetch_weather_all_zones(self):
    """
    Fetch Meteoblue multimodel forecast cho tất cả WatershedZone.
    Chạy hàng ngày lúc 00:05 (cấu hình trong settings.CELERY_BEAT_SCHEDULE).
    Retry tối đa 3 lần, mỗi lần cách nhau 5 phút nếu lỗi.
    """
    from station.models.watershed import WatershedZone
    from station.services import fetch_and_store

    zones = WatershedZone.objects.all()
    ok = fail = 0
    for zone in zones:
        try:
            result = fetch_and_store(zone, force=True)
            if result:
                ok += 1
                logger.info('[Weather] OK: %s', zone.name)
            else:
                fail += 1
                logger.warning('[Weather] FAIL (no data): %s', zone.name)
        except Exception as exc:
            fail += 1
            logger.error('[Weather] ERROR %s: %s', zone.name, exc)

    logger.info('[Weather] fetch_weather_all_zones done: %d OK, %d fail', ok, fail)
    return {'ok': ok, 'fail': fail}


@shared_task(bind=True, max_retries=2, default_retry_delay=60)
def fetch_weather_zone(self, zone_id: int):
    """
    Fetch forecast cho 1 zone cụ thể (dùng khi cần refresh thủ công từ code).
    """
    from station.models.watershed import WatershedZone
    from station.services import fetch_and_store

    try:
        zone = WatershedZone.objects.get(pk=zone_id)
    except WatershedZone.DoesNotExist:
        logger.error('[Weather] Zone %d not found', zone_id)
        return None

    result = fetch_and_store(zone, force=True)
    logger.info('[Weather] fetch_weather_zone %s: %s', zone.name, 'OK' if result else 'FAIL')
    return bool(result)


# ══════════════════════════════════════════════════════════
# Task 4: Reset cảm biến mưa (DI1) lúc 0h
# Lịch: cố định 00:00 mỗi ngày
# ══════════════════════════════════════════════════════════

RESET_DI_CMD       = "reset_di"
RESET_MAX_RETRIES  = 5
RESET_RETRY_AFTER  = 60   # giây — chờ ack trước khi retry


@shared_task(bind=True, name="station.tasks.reset_rainfall_sensors")
def reset_rainfall_sensors(self):
    """
    Gửi lệnh reset DI1 = 0 xuống tất cả trạm có trong rainfall_stations.
    Tạo RainfallResetLog(status='pending') để retry_rainfall_reset theo dõi.
    Chạy lúc 00:00 hằng ngày (cấu hình trong settings.CELERY_BEAT_SCHEDULE).
    """
    import uuid
    from datetime import date
    from django.conf import settings as dj_settings
    from django.contrib.sites.models import Site
    from station.models.site_settings import SiteProfile
    from station.models.rainfall_reset import RainfallResetLog
    from mqtt_service.config_publisher import send_cmd

    try:
        site = Site.objects.get(pk=dj_settings.SITE_ID)
        profile = SiteProfile.objects.get(site=site)
    except Exception as exc:
        logger.error("[RainfallReset] Không lấy được SiteProfile: %s", exc)
        return

    stations = list(profile.rainfall_stations.all())
    if not stations:
        logger.info("[RainfallReset] Không có trạm nào được cấu hình reset DI1 — bỏ qua")
        return

    today = date.today()
    ok = fail = 0

    for station in stations:
        # Tạo hoặc lấy lại log của ngày hôm nay (idempotent)
        log, created = RainfallResetLog.objects.get_or_create(
            station=station,
            reset_date=today,
            defaults={"cmd_id": uuid.uuid4(), "status": RainfallResetLog.STATUS_PENDING},
        )

        if not created and log.status == RainfallResetLog.STATUS_ACKED:
            logger.info("[RainfallReset] %s đã ack hôm nay — bỏ qua", station.device_id)
            continue

        payload = {
            "cmd": RESET_DI_CMD,
            "cmd_id": str(log.cmd_id),
            "channel": "DI1",
        }
        sent = send_cmd(station.device_id, payload)
        if sent:
            ok += 1
            logger.info("[RainfallReset] Đã gửi reset → %s (cmd_id=%s)", station.device_id, log.cmd_id)
        else:
            fail += 1
            logger.warning("[RainfallReset] Gửi thất bại → %s", station.device_id)

    logger.info("[RainfallReset] Xong: ok=%d, fail=%d", ok, fail)
    return {"ok": ok, "fail": fail}


@shared_task(bind=True, name="station.tasks.retry_rainfall_reset")
def retry_rainfall_reset(self):
    """
    Kiểm tra các RainfallResetLog còn 'pending' đã quá RESET_RETRY_AFTER giây.
    Gửi lại lệnh reset, tăng retry_count.
    Nếu retry_count >= RESET_MAX_RETRIES → đánh dấu 'failed'.
    Chạy mỗi 1 phút (cấu hình trong settings.CELERY_BEAT_SCHEDULE).
    """
    from datetime import date, timedelta
    from django.utils import timezone as dj_tz
    from station.models.rainfall_reset import RainfallResetLog
    from mqtt_service.config_publisher import send_cmd

    cutoff = dj_tz.now() - timedelta(seconds=RESET_RETRY_AFTER)
    today = date.today()

    pending = RainfallResetLog.objects.filter(
        status=RainfallResetLog.STATUS_PENDING,
        reset_date=today,
        sent_at__lte=cutoff,
    ).select_related("station")

    retried = failed = 0
    for log in pending:
        if log.retry_count >= RESET_MAX_RETRIES:
            log.status = RainfallResetLog.STATUS_FAILED
            log.save(update_fields=["status"])
            failed += 1
            logger.warning(
                "[RainfallRetry] %s đã thất bại sau %d lần — đánh dấu failed",
                log.station.device_id, log.retry_count,
            )
            # Tạo Notification để người dùng biết cần reset thủ công
            try:
                from station.models.notification import Notification
                Notification.objects.create(
                    title=f"Reset mưa thất bại: {log.station.device_id}",
                    message=(
                        f"Lệnh reset cảm biến mưa (DI1) ngày {log.reset_date} "
                        f"cho trạm {log.station.device_id} ({log.station.name}) "
                        f"đã thất bại sau {log.retry_count} lần thử. "
                        f"Vui lòng reset thủ công tại trang Cài đặt dự án."
                    ),
                    level=Notification.LEVEL_DANGER,
                    station=log.station,
                )
            except Exception as exc:
                logger.warning("[RainfallRetry] Không tạo được Notification: %s", exc)
            try:
                from station.event_push import push_rainfall_reset
                push_rainfall_reset(log.station_id, "failed", log.retry_count)
            except Exception:
                pass
            continue

        payload = {
            "cmd": RESET_DI_CMD,
            "cmd_id": str(log.cmd_id),
            "channel": "DI1",
        }
        sent = send_cmd(log.station.device_id, payload)
        log.retry_count += 1
        log.sent_at = dj_tz.now()
        log.save(update_fields=["retry_count", "sent_at"])

        if sent:
            retried += 1
            logger.info(
                "[RainfallRetry] Gửi lại lần %d → %s",
                log.retry_count, log.station.device_id,
            )
            try:
                from station.event_push import push_rainfall_reset
                push_rainfall_reset(log.station_id, "pending", log.retry_count)
            except Exception:
                pass
        else:
            logger.warning("[RainfallRetry] Gửi lại thất bại → %s", log.station.device_id)

    if retried or failed:
        logger.info("[RainfallRetry] retried=%d, failed=%d", retried, failed)
    return {"retried": retried, "failed": failed}


# ══════════════════════════════════════════════════════════
# Task 5: Tự động reset ESP theo chu kỳ
# Lịch: động — Celery Beat cập nhật khi user đổi chu kỳ
# Gửi lệnh reset tới tất cả trạm trong auto_reset_stations
# ══════════════════════════════════════════════════════════

@shared_task(bind=True, name="station.tasks.auto_reset_stations")
def auto_reset_stations(self):
    """
    Gửi lệnh {"cmd": "reset"} tới tất cả trạm trong SiteProfile.auto_reset_stations.
    Task này chạy theo chu kỳ auto_reset_interval_minutes do user cài đặt.
    """
    from django.conf import settings as dj_settings
    from django.contrib.sites.models import Site
    from station.models.site_settings import SiteProfile
    from mqtt_service.config_publisher import send_cmd

    try:
        site = Site.objects.get(pk=dj_settings.SITE_ID)
        profile = SiteProfile.objects.get(site=site)
    except Exception as exc:
        logger.error("[AutoReset] Không lấy được SiteProfile: %s", exc)
        return

    stations = list(profile.auto_reset_stations.all())
    if not stations:
        logger.info("[AutoReset] Không có trạm nào được cấu hình auto-reset — bỏ qua")
        return

    ok = fail = 0
    for station in stations:
        sent = send_cmd(station.device_id, {"cmd": "reset"})
        from station.models.auto_reset_log import AutoResetLog
        AutoResetLog.objects.create(station=station, source=AutoResetLog.SOURCE_AUTO, success=bool(sent))
        if sent:
            ok += 1
            logger.info("[AutoReset] Reset → %s", station.device_id)
        else:
            fail += 1
            logger.warning("[AutoReset] Gửi thất bại → %s", station.device_id)

    logger.info("[AutoReset] Xong: ok=%d, fail=%d", ok, fail)
    return {"ok": ok, "fail": fail}


# ══════════════════════════════════════════════════════════
# Helper: push snapshot CVs mới nhất lên WebSocket
# ══════════════════════════════════════════════════════════

def _push_calculated_snapshot(measured_at):
    """
    Đọc CalculatedReading mới nhất của tất cả CVs rồi broadcast lên WebSocket.
    Gọi sau mỗi engine run để FE cập nhật realtime.
    """
    try:
        from station.models.calculated import CalculatedReading, CalculatedValue
        from station.event_push import push_station_data

        cv_qs = CalculatedValue.objects.all()
        snapshot = {}
        for cv in cv_qs:
            r = (
                CalculatedReading.objects
                .filter(calculated_value=cv, measured_at__lte=measured_at)
                .order_by("-measured_at")
                .values("result_value", "measured_at")
                .first()
            )
            if r:
                snapshot[cv.code] = {
                    "value": float(r["result_value"]),
                    "time": r["measured_at"].isoformat(),
                    "unit": cv.unit,
                }

        if snapshot:
            push_station_data(
                station_id="calculated",
                data={"type": "calculated_snapshot", "values": snapshot},
            )
            logger.debug("[WS Push] Snapshot %d CVs @ %s", len(snapshot), measured_at.isoformat())
    except Exception as exc:
        logger.warning("[WS Push] Lỗi push snapshot: %s", exc)


# ══════════════════════════════════════════════════════════
# Task 6: Truyền dữ liệu một DataTransmission lên Sở TN&MT
# Lịch: 1 PeriodicTask riêng mỗi record (tạo/cập nhật/xóa
#        tự động qua signal post_save/post_delete).
# Interval_minutes của record điều khiển lịch chạy.
# ══════════════════════════════════════════════════════════

@shared_task(bind=True, name="station.tasks.transmit_one_transmission")
def transmit_one_transmission(self, trans_id: int):
    """
    Gửi dữ liệu cho 1 DataTransmission.
    Được gọi bởi PeriodicTask riêng của từng record (tự tạo qua signal).
    Dispatch theo receiver_type — mỗi đơn vị tiếp nhận có handler riêng.
    """
    from station.models.data_transmission import (
        DataTransmission,
        RECEIVER_BO_CONG_THUONG,
        RECEIVER_SO_NNMT_FTP03,
    )

    try:
        trans = DataTransmission.objects.get(pk=trans_id, is_active=True)
    except DataTransmission.DoesNotExist:
        logger.warning("[DataTrans] pk=%d không tồn tại hoặc không active — bỏ qua", trans_id)
        return

    now = datetime.now(tz=dt_tz.utc)

    # ── Dispatch theo receiver_type ──────────────────────────────
    if trans.receiver_type == RECEIVER_BO_CONG_THUONG:
        from station.services.bct_transmitter import transmit_all
        stats = transmit_all(trans, now=now)

    elif trans.receiver_type == RECEIVER_SO_NNMT_FTP03:
        from station.services.ftp02_transmitter import transmit_ftp02
        result = transmit_ftp02(trans, now=now)
        stats = {'ok': 1 if result.get('success') else 0,
                 'fail': 0 if result.get('success') else 1, 'skip': 0}

    else:
        # WebService_01: SO_TNMT, CUC_TNN, và các Sở khác cùng giao thức GET ?DATA=
        from station.services.sotnmt_transmitter import transmit_all
        stats = transmit_all(trans, now=now)

    logger.info(
        "[DataTrans] pk=%d %s [%s] → ok=%d fail=%d skip=%d",
        trans.pk, trans.plant_symbol, trans.receiver_type,
        stats['ok'], stats['fail'], stats['skip'],
    )
    return stats
