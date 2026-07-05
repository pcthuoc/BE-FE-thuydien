"""
signals.py — Invalidate Redis cache bảng nội suy khi dữ liệu thay đổi.

Khi admin upload file CSV mới hoặc sửa InterpolationRow,
Redis key itbl:<table_id> bị xoá → engine lần sau sẽ load lại từ DB.

Ngoài ra: tự động đồng bộ lịch PeriodicTask run-calculation-engine
khi SiteProfile.calc_interval_minutes thay đổi.
"""

import logging

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

logger = logging.getLogger(__name__)

ENGINE_TASK_NAME = "run-calculation-engine"
ENGINE_TASK_PATH = "station.tasks.run_calculation_engine"


# ──────────────────────────────────────────────────────────
# Helper: đồng bộ lịch Beat của run-calculation-engine
# ──────────────────────────────────────────────────────────

def sync_engine_beat_schedule(interval_minutes: int) -> None:
    """
    Cập nhật (hoặc tạo mới) PeriodicTask 'run-calculation-engine'
    với crontab minute='*/N' để task chạy đúng mốc wall-clock.

    Gọi từ:
      - signal post_save SiteProfile (khi admin đổi calc_interval_minutes)
      - StationConfig.ready() khi app khởi động / worker restart
    """
    try:
        from django_celery_beat.models import CrontabSchedule, PeriodicTask

        crontab, _ = CrontabSchedule.objects.get_or_create(
            minute=f"*/{interval_minutes}",
            hour="*",
            day_of_week="*",
            day_of_month="*",
            month_of_year="*",
            defaults={"timezone": "Asia/Ho_Chi_Minh"},
        )

        task, created = PeriodicTask.objects.get_or_create(
            name=ENGINE_TASK_NAME,
            defaults={
                "task": ENGINE_TASK_PATH,
                "crontab": crontab,
                "enabled": True,
            },
        )
        if not created and task.crontab_id != crontab.id:
            task.crontab = crontab
            task.task = ENGINE_TASK_PATH
            task.save(update_fields=["crontab", "task"])
            logger.info(
                "[Beat] run-calculation-engine → crontab đã cập nhật: */%d phút",
                interval_minutes,
            )
        elif created:
            logger.info(
                "[Beat] run-calculation-engine → PeriodicTask mới tạo: */%d phút",
                interval_minutes,
            )
        else:
            logger.debug(
                "[Beat] run-calculation-engine → lịch không đổi: */%d phút",
                interval_minutes,
            )
    except Exception:
        logger.warning("[Beat] Không thể sync lịch run-calculation-engine", exc_info=True)


def _invalidate(table_id: int) -> None:
    from station.services.calculation_engine import invalidate_table_cache
    invalidate_table_cache(table_id)


def _trigger_engine() -> None:
    """Trigger run_calculation_engine ngay lập tức qua Celery."""
    try:
        from station.tasks import run_calculation_engine
        run_calculation_engine.delay()
        logger.info("[Signal] Đã trigger run_calculation_engine.delay()")
    except Exception:
        logger.warning("[Signal] Không thể trigger engine task", exc_info=True)


@receiver(post_save, sender="station.InterpolationTable")
def on_interpolation_table_save(sender, instance, **kwargs):
    """Invalidate khi bảng nội suy được lưu (upload CSV, sửa metadata)."""
    _invalidate(instance.pk)
    # Không trigger engine ở đây — rows có thể chưa được insert (bulk_create sau)
    # Engine sẽ được trigger từ view sau khi insert rows xong.


@receiver(post_save, sender="station.InterpolationRow")
def on_interpolation_row_save(sender, instance, **kwargs):
    """Invalidate + trigger engine khi một row trong bảng bị sửa (qua admin/shell)."""
    _invalidate(instance.table_id)
    _trigger_engine()


@receiver(post_delete, sender="station.InterpolationRow")
def on_interpolation_row_delete(sender, instance, **kwargs):
    """Invalidate + trigger engine khi một row bị xoá."""
    _invalidate(instance.table_id)
    _trigger_engine()


# ──────────────────────────────────────────────────────────
# Signal: CalculatedValue → invalidate cache + trigger engine
# ──────────────────────────────────────────────────────────

@receiver(post_save, sender="station.CalculatedValue")
def on_calculated_value_save(sender, instance, **kwargs):
    """
    Khi cấu hình CalculatedValue thay đổi (đổi sensor, bảng nội suy, công thức...):
    - Invalidate Redis cache bảng nội suy liên quan (nếu có)
    - Trigger engine tính toán lại ngay
    """
    if instance.interpolation_table_id:
        _invalidate(instance.interpolation_table_id)
    _trigger_engine()


@receiver(post_delete, sender="station.CalculatedValue")
def on_calculated_value_delete(sender, instance, **kwargs):
    """Trigger engine khi CV bị xóa để cập nhật kết quả."""
    _trigger_engine()


# ──────────────────────────────────────────────────────────
# Signal: SiteProfile → auto-sync lịch engine khi đổi interval
# ──────────────────────────────────────────────────────────

@receiver(post_save, sender="station.SiteProfile")
def on_site_profile_save(sender, instance, **kwargs):
    """
    Khi admin lưu SiteProfile (thay đổi calc_interval_minutes),
    tự động cập nhật PeriodicTask run-calculation-engine trong DB.
    """
    sync_engine_beat_schedule(instance.calc_interval_minutes)


# ──────────────────────────────────────────────────────────
# Signal: Sensor config tables → auto-sync StationSensor
# ──────────────────────────────────────────────────────────

_SENSOR_CONFIG_SENDERS = (
    "station.AnalogChannelConfig",
    "station.EncoderChannelConfig",
    "station.DigitalInputConfig",
    "station.RS485Bus1SensorConfig",
    "station.RS485Bus2SensorConfig",
    "station.ModbusTcpSensorConfig",
    "station.IEC62056SensorConfig",
)


def _connect_sensor_sync_signals():
    from station.services.station_sensor_sync import upsert_from_config, delete_for_config

    def _on_save(sender, instance, **kwargs):
        if kwargs.get('raw'):   # loaddata / fixture → bỏ qua
            return
        try:
            upsert_from_config(instance)
        except Exception as e:
            logger.warning("station_sensor_sync upsert failed for %s: %s", instance, e)

    def _on_delete(sender, instance, **kwargs):
        try:
            delete_for_config(instance)
        except Exception as e:
            logger.warning("station_sensor_sync delete failed for %s: %s", instance, e)

    for sender_label in _SENSOR_CONFIG_SENDERS:
        post_save.connect(_on_save, sender=sender_label, weak=False,
                          dispatch_uid=f"sensor_sync_save_{sender_label}")
        post_delete.connect(_on_delete, sender=sender_label, weak=False,
                            dispatch_uid=f"sensor_sync_delete_{sender_label}")


_connect_sensor_sync_signals()


# ──────────────────────────────────────────────────────────
# Signal: SensorReading post_save → update StationSensor snapshot
# (last_raw_value / last_real_value / last_measured_at)
# ──────────────────────────────────────────────────────────

@receiver(post_save, sender="station.SensorReading", dispatch_uid="snapshot_update_on_reading")
def update_station_sensor_snapshot(sender, instance, created, **kwargs):
    """Cập nhật snapshot trên StationSensor khi có reading mới (chỉ realtime)."""
    if not created:
        return
    # Chỉ cập nhật từ realtime — backfill không được ghi đè
    if getattr(instance, "ingest_type", None) != getattr(sender, "INGEST_REALTIME", "realtime"):
        return
    try:
        from station.models.calculated import StationSensor
        # Chỉ ghi đè nếu measured_at mới hơn snapshot hiện tại
        ss = StationSensor.objects.filter(
            station_id=instance.station_id,
            channel_type=instance.channel_type,
            channel_code=instance.channel_code,
        ).first()
        if not ss:
            return
        if ss.last_measured_at and instance.measured_at and instance.measured_at < ss.last_measured_at:
            return
        ss.last_raw_value = instance.raw_value
        ss.last_real_value = instance.real_value
        ss.last_measured_at = instance.measured_at
        ss.save(update_fields=["last_raw_value", "last_real_value", "last_measured_at"])
    except Exception as e:
        logger.warning("update_station_sensor_snapshot failed: %s", e)


# ──────────────────────────────────────────────────────────
# Signal: DataTransmission → tự đăng ký / cập nhật / xóa PeriodicTask
# ──────────────────────────────────────────────────────────

_TRANS_TASK_PATH = "station.tasks.transmit_one_transmission"


def sync_transmission_beat_schedule(trans) -> None:
    """
    Tạo hoặc cập nhật PeriodicTask riêng cho 1 DataTransmission.
    - is_active=True  → enabled=True
    - is_active=False → enabled=False (giữ record, chỉ tắt)

    Crontab:
      delay=0          → minute=*/interval  (căn phút chẵn: :00,:15,:30,:45)
      delay>0, 60%interval==0 → minute=D,D+I,D+2I,...  (căn có offset)
      delay>0, khác    → minute=*/interval  (gần đúng, bỏ offset)
    """
    import json
    try:
        from django_celery_beat.models import CrontabSchedule, PeriodicTask

        task_name = f"data-transmission-{trans.pk}"
        interval  = max(trans.interval_minutes or 15, 1)
        delay     = (trans.delay_minutes or 0) % interval

        if delay == 0:
            minute_str = f"*/{interval}"
        elif 60 % interval == 0:
            # Build danh sách phút có offset: delay, delay+interval, delay+2*interval, ...
            slots = [str(delay + i * interval) for i in range(60 // interval)]
            minute_str = ",".join(slots)
        else:
            minute_str = f"*/{interval}"  # interval lẻ: dùng */N, bỏ offset

        cron, _ = CrontabSchedule.objects.get_or_create(
            minute=minute_str,
            hour="*",
            day_of_week="*",
            day_of_month="*",
            month_of_year="*",
            defaults={"timezone": "Asia/Ho_Chi_Minh"},
        )

        PeriodicTask.objects.update_or_create(
            name=task_name,
            defaults={
                "task":     _TRANS_TASK_PATH,
                "crontab":  cron,
                "interval": None,
                "solar":    None,
                "clocked":  None,
                "enabled":  trans.is_active,
                "kwargs":   json.dumps({"trans_id": trans.pk}),
            },
        )
        logger.info(
            "[Beat] DataTransmission pk=%d '%s' → PeriodicTask '%s' enabled=%s minute='%s'",
            trans.pk, trans.plant_symbol, task_name, trans.is_active, minute_str,
        )
    except Exception:
        logger.warning(
            "[Beat] Không thể sync PeriodicTask cho DataTransmission pk=%d", trans.pk,
            exc_info=True,
        )


@receiver(post_save, sender="station.DataTransmission",
          dispatch_uid="datatrans_beat_sync_save")
def on_data_transmission_save(sender, instance, **kwargs):
    """Tự động tạo/cập nhật PeriodicTask khi DataTransmission được lưu."""
    sync_transmission_beat_schedule(instance)


@receiver(post_delete, sender="station.DataTransmission",
          dispatch_uid="datatrans_beat_sync_delete")
def on_data_transmission_delete(sender, instance, **kwargs):
    """Xóa PeriodicTask khi DataTransmission bị xóa."""
    try:
        from django_celery_beat.models import PeriodicTask
        deleted, _ = PeriodicTask.objects.filter(
            name=f"data-transmission-{instance.pk}"
        ).delete()
        if deleted:
            logger.info(
                "[Beat] Đã xóa PeriodicTask 'data-transmission-%d'", instance.pk,
            )
    except Exception:
        logger.warning(
            "[Beat] Không thể xóa PeriodicTask cho DataTransmission pk=%d", instance.pk,
            exc_info=True,
        )

