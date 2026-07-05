"""station_sensor_sync.py
Đồng bộ bảng StationSensor (bảng "list sensor của trạm" dùng cho CalculatedValue,
admin, v.v.) với 7 bảng config gốc:
    AnalogChannelConfig, EncoderChannelConfig, DigitalInputConfig,
    RS485Bus1SensorConfig, RS485Bus2SensorConfig, ModbusTcpSensorConfig,
    IEC62056SensorConfig

Quy ước:
- channel_type lấy từ map cố định (CHANNEL_TYPE_MAP).
- channel_code = cfg.channel_code (đã chuẩn hóa A1..A8, E1..E2, DI1, V1..Vn).
- Chỉ tạo StationSensor cho config is_active=True; nếu config bị deactivate /
  xóa → xóa StationSensor tương ứng (CASCADE-on-FK đã xử lý CalculatedValue).
"""

from typing import Iterable

from station.models import StationSensor


# Map model → (channel_type, name_field)
def _model_meta():
    """Lazy import để tránh circular."""
    from station.models.sensor import (
        AnalogChannelConfig, EncoderChannelConfig, DigitalInputConfig,
        RS485Bus1SensorConfig, RS485Bus2SensorConfig,
        ModbusTcpSensorConfig, IEC62056SensorConfig,
    )
    return [
        (AnalogChannelConfig,    "analog",   "display_name"),
        (EncoderChannelConfig,   "encoder",  "display_name"),
        (DigitalInputConfig,     "di",       "display_name"),
        (RS485Bus1SensorConfig,  "rs485_1",  "sensor_name"),
        (RS485Bus2SensorConfig,  "rs485_2",  "sensor_name"),
        (ModbusTcpSensorConfig,  "tcp",      "sensor_name"),
        (IEC62056SensorConfig,   "iec62056", "sensor_name"),
    ]


def upsert_from_config(cfg) -> "StationSensor | None":
    """Tạo/cập nhật StationSensor từ 1 config. Trả None nếu config không active
    (và xóa StationSensor tương ứng nếu có)."""
    ch_type = _channel_type_of(cfg)
    if ch_type is None:
        return None

    if not getattr(cfg, "is_active", False):
        StationSensor.objects.filter(
            station_id=cfg.station_id,
            channel_type=ch_type,
            channel_code=cfg.channel_code,
        ).delete()
        return None

    name_val = (
        getattr(cfg, "sensor_name", None)
        or getattr(cfg, "display_name", None)
        or cfg.channel_code
    )
    ss, _ = StationSensor.objects.update_or_create(
        station_id=cfg.station_id,
        channel_type=ch_type,
        channel_code=cfg.channel_code,
        defaults={
            "sensor_code": cfg.channel_code,
            "name": name_val,
            "unit": cfg.unit or "",
        },
    )
    return ss


def delete_for_config(cfg) -> int:
    """Xóa StationSensor tương ứng khi config bị xóa."""
    ch_type = _channel_type_of(cfg)
    if ch_type is None:
        return 0
    n, _ = StationSensor.objects.filter(
        station_id=cfg.station_id,
        channel_type=ch_type,
        channel_code=cfg.channel_code,
    ).delete()
    return n


def _channel_type_of(cfg) -> str | None:
    cls_name = cfg.__class__.__name__
    return {
        "AnalogChannelConfig":    "analog",
        "EncoderChannelConfig":   "encoder",
        "DigitalInputConfig":     "di",
        "RS485Bus1SensorConfig":  "rs485_1",
        "RS485Bus2SensorConfig":  "rs485_2",
        "ModbusTcpSensorConfig":  "tcp",
        "IEC62056SensorConfig":   "iec62056",
    }.get(cls_name)


def sync_all() -> dict:
    """Quét toàn bộ 7 config table, đồng bộ về StationSensor.
    Trả về thống kê {channel_type: {created, updated, deleted}}."""
    stats: dict = {}
    for Model, ch_type, name_field in _model_meta():
        created = updated = 0
        for cfg in Model.objects.filter(is_active=True):
            ss = StationSensor.objects.filter(
                station_id=cfg.station_id,
                channel_type=ch_type,
                channel_code=cfg.channel_code,
            ).first()
            if ss is None:
                upsert_from_config(cfg)
                created += 1
            else:
                upsert_from_config(cfg)
                updated += 1
        # Xóa StationSensor "mồ côi" (không có config active tương ứng)
        active_codes = set(
            Model.objects.filter(is_active=True).values_list("station_id", "channel_code")
        )
        orphan_qs = StationSensor.objects.filter(channel_type=ch_type)
        deleted = 0
        for ss in orphan_qs:
            if (ss.station_id, ss.channel_code) not in active_codes:
                ss.delete()
                deleted += 1
        stats[ch_type] = {"created": created, "updated": updated, "deleted": deleted}
    return stats
