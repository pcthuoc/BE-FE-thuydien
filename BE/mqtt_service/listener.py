"""
MQTT Listener — subscribe station/# và xử lý dữ liệu.
Tương thích paho-mqtt ≥ 2.0 (CallbackAPIVersion.VERSION2).

Xử lý topic:
  station/{device_id}/data   → parse + lưu SensorReading + push WebSocket
  station/{device_id}/config → nhận config từ phần cứng → cập nhật DB
  station/{device_id}/status → log (TODO: xử lý sau)
"""

import json
import logging
import time
import uuid
from datetime import datetime
from decimal import Decimal, InvalidOperation

import paho.mqtt.client as mqtt
from django.conf import settings
from django.db import models
from django.utils import timezone as dj_tz

logger = logging.getLogger("mqtt_service")

# Các group hợp lệ theo protocol
VALID_GROUPS = {"analog", "encoder", "di", "rs485_1", "rs485_2", "tcp", "iec62056"}


# ── Topic routing ───────────────────────────────────────

def _parse_topic(topic):
    """
    Parse 'station/{device_id}/data' → ('data', device_id)
    Return (None, None) nếu topic không hợp lệ.
    """
    parts = topic.split("/")
    if len(parts) == 3 and parts[0] == "station":
        return parts[2], parts[1]  # (suffix, device_id)
    return None, None


# ── Parse & save data ──────────────────────────────────

def _to_decimal(value):
    """Chuyển raw/real thành Decimal, trả None nếu lỗi."""
    if value is None:
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None


def _parse_timestamp(ts_str):
    """Parse ISO 8601 timestamp, trả None nếu lỗi.
    Firmware gửi giờ Việt Nam (+07:00) — nếu không có tzinfo thì make_aware theo Asia/Ho_Chi_Minh.
    """
    if not ts_str:
        return None
    try:
        dt = datetime.fromisoformat(ts_str)
        if dt.tzinfo is None:
            # Naive → firmware gửi giờ VN, gán đúng múi giờ dự án (UTC+7)
            dt = dj_tz.make_aware(dt)
        return dt
    except (ValueError, TypeError):
        return None


def _update_station_sensor_snapshot(station, readings):
    """
    Cập nhật StationSensor.last_raw/real/measured_at với giá trị mới nhất trong batch.
    Chỉ update nếu reading mới hơn snapshot hiện tại.
    """
    from station.models.calculated import StationSensor

    # Tìm reading mới nhất theo (channel_type, channel_code)
    latest: dict = {}
    for r in readings:
        if r.real_value is None:
            continue
        key = (r.channel_type, r.channel_code)
        if key not in latest or r.measured_at > latest[key].measured_at:
            latest[key] = r

    for (ch_type, ch_code), r in latest.items():
        StationSensor.objects.filter(
            station=station,
            channel_type=ch_type,
            channel_code=ch_code,
        ).filter(
            # Chỉ update nếu chưa có snapshot hoặc reading mới hơn
            models.Q(last_measured_at__isnull=True) | models.Q(last_measured_at__lt=r.measured_at)
        ).update(
            last_raw_value=r.raw_value,
            last_real_value=r.real_value,
            last_measured_at=r.measured_at,
        )


def _evaluate_sensor_alert_rules(station, readings):
    """
    Sau khi lưu SensorReading, đánh giá các AlertRule có source_type='sensor'.
    Chỉ đánh giá reading mới nhất của mỗi (channel_type, channel_code).
    """
    import logging
    _log = logging.getLogger(__name__)
    try:
        from station.models.calculated import StationSensor
        from station.services.alert_engine import evaluate_rules_for_sensor

        # Lấy reading mới nhất theo (channel_type, channel_code)
        latest: dict = {}
        for r in readings:
            if r.real_value is None:
                continue
            key = (r.channel_type, r.channel_code)
            if key not in latest or r.measured_at > latest[key].measured_at:
                latest[key] = r

        for (ch_type, ch_code), r in latest.items():
            sensors = StationSensor.objects.filter(
                station=station,
                channel_type=ch_type,
                channel_code=ch_code,
            )
            for sensor in sensors:
                evaluate_rules_for_sensor(sensor, float(r.real_value))
    except Exception as _ae:
        _log.warning("[AlertEngine] sensor evaluate error: %s", _ae)


def _handle_data(device_id, payload):
    """
    Xử lý station/{device_id}/data:
    1. Tìm Station theo device_id
    2. Parse từng group → từng sensor
    3. Bulk create SensorReading
    4. Push lên WebSocket
    """
    from station.models import Station
    from station.models.reading import SensorReading
    from station.event_push import push_station_data

    # 1. Tìm trạm
    try:
        station = Station.objects.get(device_id=device_id)
    except Station.DoesNotExist:
        logger.warning("Trạm không tồn tại: %s", device_id)
        return

    # 2. Parse từng group
    readings = []
    ws_data = {}  # data cho WebSocket push
    now = dj_tz.now()

    # Mỗi payload là 1 phiên gửi — gán batch_id chung cho tất cả kênh
    batch_id = uuid.uuid4()

    # ingest_type do firmware khai báo, mặc định là realtime
    raw_ingest = payload.get("ingest_type", "realtime")
    from station.models.reading import SensorReading as SR
    ingest_type = (
        SR.INGEST_BACKFILL
        if raw_ingest == SR.INGEST_BACKFILL
        else SR.INGEST_REALTIME
    )

    for group_name, group_data in payload.items():
        if group_name not in VALID_GROUPS:
            logger.debug("Bỏ qua group không hợp lệ: %s", group_name)
            continue

        if not isinstance(group_data, dict):
            continue

        # Lấy timestamp của group
        raw_ts_str = group_data.get("ts")
        ts = _parse_timestamp(raw_ts_str)
        if ts is None:
            logger.warning("[%s] Group '%s' thiếu ts hợp lệ, dùng server time",
                           device_id, group_name)
            ts = now
        else:
            logger.debug("[%s] ts raw='%s' → parsed=%s (tzinfo=%s)",
                         device_id, raw_ts_str, ts, ts.tzinfo)

        # Tính delay
        delay = int((now - ts).total_seconds()) if ts else None

        # Parse từng sensor trong group
        ws_group = {}
        for channel_code, sensor_val in group_data.items():
            if channel_code == "ts":
                continue

            # sensor_val = {"raw": ..., "real": ...} hoặc null
            if sensor_val is None:
                # Sensor lỗi — vẫn ghi nhận với raw=None, real=None
                readings.append(SensorReading(
                    station=station,
                    channel_type=group_name,
                    channel_code=channel_code,
                    raw_value=None,
                    real_value=None,
                    measured_at=ts,
                    delay_seconds=delay,
                    is_late=delay is not None and delay > 300,
                    batch_id=batch_id,
                    ingest_type=ingest_type,
                ))
                ws_group[channel_code] = None
                continue

            if not isinstance(sensor_val, dict):
                continue

            raw = _to_decimal(sensor_val.get("raw"))
            real = _to_decimal(sensor_val.get("real"))

            readings.append(SensorReading(
                station=station,
                channel_type=group_name,
                channel_code=channel_code,
                raw_value=raw,
                real_value=real,
                measured_at=ts,
                delay_seconds=delay,
                is_late=delay is not None and delay > 300,
                batch_id=batch_id,
                ingest_type=ingest_type,
            ))

            ws_group[channel_code] = {
                "raw": float(raw) if raw is not None else None,
                "real": float(real) if real is not None else None,
                "ts": ts.strftime("%H:%M:%S %d/%m") if ts else "",
            }

        if ws_group:
            ws_data[group_name] = ws_group

    # 3. Bulk save — lọc trùng trước khi lưu (firmware có thể gửi lại cùng 1 batch)
    if readings:
        is_realtime_debug = station.debug_mode and ingest_type == SR.INGEST_REALTIME

        # Debug mode chỉ để quan sát realtime trên UI, không lưu lịch sử vào DB.
        if is_realtime_debug:
            logger.info("[%s] DEBUG mode: bỏ lưu %d realtime readings vào DB", device_id, len(readings))
        else:
            existing = set(
                SensorReading.objects.filter(
                    station=station,
                    measured_at__in={r.measured_at for r in readings},
                ).values_list("channel_type", "channel_code", "measured_at")
            )
            to_save = [
                r for r in readings
                if (r.channel_type, r.channel_code, r.measured_at) not in existing
            ]
            if to_save:
                SensorReading.objects.bulk_create(to_save)
                label = "BACKFILL" if ingest_type == SR.INGEST_BACKFILL else "REALTIME"
                first_ts = min(r.measured_at for r in to_save)
                logger.info("[%s] Lưu %d readings [%s] measured_at=%s",
                            device_id, len(to_save), label,
                            first_ts.strftime("%Y-%m-%d %H:%M:%S"))

                # Cập nhật snapshot mới nhất vào StationSensor
                # (engine đọc trực tiếp từ đây — không cần query lịch sử)
                _update_station_sensor_snapshot(station, to_save)

                # Evaluate alert rules (chỉ realtime)
                if ingest_type != SR.INGEST_BACKFILL:
                    _evaluate_sensor_alert_rules(station, to_save)
            else:
                logger.debug("[%s] Bỏ qua %d readings trùng lặp", device_id, len(readings))

    # 4. Push WebSocket — chỉ push khi là realtime, không push backfill lên live dashboard
    if ws_data and ingest_type != SR.INGEST_BACKFILL:
        try:
            push_station_data(station.pk, ws_data)
        except Exception as e:
            logger.debug("WebSocket push lỗi (OK nếu chưa chạy Channels): %s", e)

    # 5. Cập nhật last_seen_at — chỉ cập nhật status "online" khi là realtime
    if ingest_type == SR.INGEST_BACKFILL:
        # Backfill: chỉ cập nhật last_seen_at, không đổi station_status
        Station.objects.filter(pk=station.pk).update(last_seen_at=now)
    else:
        Station.objects.filter(pk=station.pk).update(
            last_seen_at=now,
            station_status="online",
        )


# ── Handle status từ phần cứng ─────────────────────────

def _handle_status(device_id, payload):
    """
    Xử lý station/{device_id}/status từ firmware.

    Firmware gửi khi boot/reconnect:
      {"status": "online", "ts": "...", "wifi_ssid": "MyNet",
       "mqtt_host": "192.168.1.1", "mqtt_port": 1883, "fw_version": "1.0.2"}

    Firmware gửi khi pong:
      {"pong": true, "ts": "..."}
    """
    from station.models import Station

    # Bỏ qua pong (chỉ log)
    if payload.get("pong"):
        logger.debug("[%s] pong nhận được", device_id)
        return

    try:
        station = Station.objects.get(device_id=device_id)
    except Station.DoesNotExist:
        logger.warning("[%s] station không tồn tại (status)", device_id)
        return

    update_fields = []

    # Sync network info từ firmware nếu có
    if payload.get("wifi_ssid") is not None:
        station.device_wifi_ssid = str(payload["wifi_ssid"])[:64]
        update_fields.append("device_wifi_ssid")

    _wifi_pass = payload.get("wifi_pass") or payload.get("wifi_password")
    if _wifi_pass is not None:
        station.device_wifi_password = str(_wifi_pass)[:128]
        update_fields.append("device_wifi_password")

    if payload.get("mqtt_host") is not None:
        station.device_mqtt_host = str(payload["mqtt_host"])[:128]
        update_fields.append("device_mqtt_host")

    if payload.get("mqtt_port") is not None:
        try:
            station.device_mqtt_port = int(payload["mqtt_port"])
            update_fields.append("device_mqtt_port")
        except (ValueError, TypeError):
            pass

    if payload.get("fw_version") is not None:
        station.device_firmware_version = str(payload["fw_version"])[:32]
        update_fields.append("device_firmware_version")

    # ── OTA progress từ device ──
    ota_status = payload.get("ota_status")
    if ota_status is not None:
        from station.event_push import push_ota_log

        ota_status = str(ota_status)[:20]
        ota_progress = int(payload.get("ota_progress", 0))
        ota_error = str(payload.get("ota_error", ""))[:255]
        fw_ver = str(payload.get("fw_version", ""))[:32]

        station.ota_status = ota_status
        station.ota_progress = min(ota_progress, 100)
        update_fields.extend(["ota_status", "ota_progress"])

        # Build log message
        status_labels = {
            "downloading": f"Đang tải firmware... {ota_progress}%",
            "flashing": "Đang flash firmware...",
            "rebooting": "Đang khởi động lại...",
            "done": f"✓ Cập nhật thành công! FW: {fw_ver}" if fw_ver else "✓ Cập nhật thành công!",
            "failed": f"✗ Lỗi: {ota_error}" if ota_error else "✗ Cập nhật thất bại!",
        }
        log_msg = status_labels.get(ota_status, f"OTA: {ota_status}")

        station.ota_message = log_msg
        update_fields.append("ota_message")

        logger.info("[%s] OTA: %s (%d%%)", device_id, ota_status, ota_progress)

        push_ota_log(
            station.pk,
            log_msg,
            ota_status=ota_status,
            ota_progress=ota_progress,
            fw_version=fw_ver,
        )

    if update_fields:
        station.save(update_fields=update_fields)
        logger.info("[%s] Cập nhật network info: %s", device_id, update_fields)

    # Boot diagnostics — chỉ log, không lưu DB
    hw_keys = [k for k in ("hw_rtc", "hw_ads", "hw_w5500") if k in payload]
    if hw_keys:
        diag = {k: payload[k] for k in hw_keys}
        logger.info("[%s] Boot diagnostics: %s", device_id, diag)


# ── Handle config từ phần cứng ─────────────────────────


def _get_model_for_group(group_name):
    """Return model class cho group_name, hoặc None."""
    from station.models import (
        AnalogChannelConfig, EncoderChannelConfig, DigitalInputConfig,
        RS485Bus1SensorConfig, RS485Bus2SensorConfig,
        ModbusTcpSensorConfig, IEC62056SensorConfig,
    )
    return {
        "analog": AnalogChannelConfig,
        "encoder": EncoderChannelConfig,
        "di": DigitalInputConfig,
        "rs485_1": RS485Bus1SensorConfig,
        "rs485_2": RS485Bus2SensorConfig,
        "tcp": ModbusTcpSensorConfig,
        "iec62056": IEC62056SensorConfig,
    }.get(group_name)


# Groups có channel_code cố định (A1-A8, E1-E2, DI1)
FIXED_CHANNEL_GROUPS = {"analog", "encoder", "di"}

# Groups có channel_code động (V1, V2, ...)
DYNAMIC_CHANNEL_GROUPS = {"rs485_1", "rs485_2", "tcp", "iec62056"}


def _find_sensor(station, group_name, channel_code):
    """
    Tìm sensor config record theo group + channel code.
    Return sensor instance hoặc None.
    """
    model = _get_model_for_group(group_name)
    if model is None:
        return None
    try:
        return model.objects.get(station=station, channel_code=channel_code)
    except model.DoesNotExist:
        return None


def _check_duplicate_hardware(station, group_name, sensor, params):
    """
    Kiểm tra xem có sensor khác cùng trạm trùng hardware params không.
    Nếu có → tạo Notification cảnh báo cho admin.
    """
    model = _get_model_for_group(group_name)
    if model is None:
        return

    duplicates = None
    detail = ""

    try:
        if group_name in ("rs485_1", "rs485_2", "tcp"):
            register_val = params.get("register", params.get("register_address"))
            slave_id = params.get("slave_id", 1)
            func_code = params.get("function_code", "03")
            if register_val is not None:
                duplicates = model.objects.filter(
                    station=station,
                    slave_id=slave_id,
                    function_code=func_code,
                    register_address=int(register_val),
                ).exclude(pk=sensor.pk)
                detail = f"slave_id={slave_id}, function_code={func_code}, register={register_val}"

        elif group_name == "iec62056":
            obis = params.get("obis_code")
            if obis:
                duplicates = model.objects.filter(
                    station=station, obis_code=str(obis),
                ).exclude(pk=sensor.pk)
                detail = f"obis_code={obis}"

        if duplicates and duplicates.exists():
            dup_codes = ", ".join(d.channel_code for d in duplicates[:5])
            from station.models.notification import Notification
            Notification.objects.create(
                title=f"Trùng cấu hình {group_name}/{sensor.channel_code}",
                message=(
                    f"Trạm {station.name} ({station.device_id}): "
                    f"Sensor {sensor.channel_code} trùng thông số phần cứng "
                    f"({detail}) với sensor đã có: {dup_codes}.\n"
                    f"Vui lòng kiểm tra lại cấu hình."
                ),
                level=Notification.LEVEL_WARNING,
                station=station,
            )
            logger.warning("[%s] %s/%s trùng hardware params với: %s",
                           station.device_id, group_name, sensor.channel_code, dup_codes)
    except Exception as e:
        logger.error("Lỗi kiểm tra trùng hardware: %s", e)


def _create_sensor(station, group_name, channel_code, params):
    """
    Tự tạo sensor config mới từ payload firmware.

    - Fixed groups (analog, encoder, di): tạo với station + channel_code.
    - Dynamic groups (rs485_1/2, tcp, iec62056): tạo với hardware fields từ firmware.
      channel_code do firmware gửi (V1, V2...) hoặc model tự auto-assign.

    Return sensor instance hoặc None nếu thiếu dữ liệu bắt buộc.
    """
    model = _get_model_for_group(group_name)
    if model is None:
        return None

    # Firmware gửi "register" nhưng model dùng "register_address"
    FIELD_ALIAS = {"register": "register_address"}

    try:
        if group_name in FIXED_CHANNEL_GROUPS:
            # Analog / Encoder / DI — chỉ cần station + channel_code
            sensor = model(station=station, channel_code=channel_code)

        elif group_name in ("rs485_1", "rs485_2", "tcp"):
            # Modbus-based — cần register_address, sensor_name (optional từ FW)
            register_val = params.get("register", params.get("register_address"))
            if register_val is None:
                logger.warning("[%s] Không tạo %s/%s: thiếu register_address",
                               station.device_id, group_name, channel_code)
                return None

            kwargs = {
                "station": station,
                "sensor_name": params.get("sensor_name", f"{group_name}_{channel_code}"),
                "register_address": int(register_val),
            }

            # Gán channel_code nếu firmware gửi (V1, V2...)
            # Nếu rỗng, model.save() sẽ tự auto-assign
            if channel_code:
                kwargs["channel_code"] = channel_code

            # Hardware fields optional có default trong model
            for fw_key in ("slave_id", "function_code", "data_type", "register_order"):
                if fw_key in params:
                    kwargs[fw_key] = params[fw_key]

            # Modbus TCP thêm host + port
            if group_name == "tcp":
                if params.get("host") is None:
                    logger.warning("[%s] Không tạo tcp/%s: thiếu host",
                                   station.device_id, channel_code)
                    return None
                kwargs["host"] = str(params["host"])
                if "port" in params:
                    kwargs["port"] = int(params["port"])

            sensor = model(**kwargs)

        elif group_name == "iec62056":
            # IEC 62056 — cần obis_code
            obis = params.get("obis_code")
            if not obis:
                logger.warning("[%s] Không tạo iec62056/%s: thiếu obis_code",
                               station.device_id, channel_code)
                return None

            kwargs = {
                "station": station,
                "sensor_name": params.get("sensor_name", f"iec62056_{channel_code}"),
                "obis_code": str(obis),
            }
            if channel_code:
                kwargs["channel_code"] = channel_code
            for fw_key in ("meter_address", "baudrate"):
                if fw_key in params:
                    kwargs[fw_key] = params[fw_key]

            sensor = model(**kwargs)
        else:
            return None

        # is_active mặc định False — sensor được tạo ở trạng thái inactive
        sensor.save()
        logger.info("[%s] Tự tạo sensor %s/%s", station.device_id, group_name,
                    sensor.channel_code)

        # Kiểm tra trùng hardware params → thông báo cảnh báo
        _check_duplicate_hardware(station, group_name, sensor, params)

        return sensor

    except Exception as e:
        logger.error("[%s] Lỗi tạo sensor %s/%s: %s",
                     station.device_id, group_name, channel_code, e)
        return None


def _handle_config(device_id, payload):
    """
    Xử lý station/{device_id}/config từ phần cứng (source=device):
    Cập nhật calc fields + hardware fields (slave_id, register, host, port...) từ phần cứng vào DB.
    Bỏ qua nếu source=server (do chính server gửi).
    """
    from station.models import Station

    # Bỏ qua message do chính server gửi
    source = payload.get("source", "device")
    if source == "server":
        print(f"[LISTENER] Bỏ qua config source=server")
        return

    try:
        station = Station.objects.get(device_id=device_id)
    except Station.DoesNotExist:
        print(f"[LISTENER] Trạm {device_id} không tồn tại!")
        return

    updated = 0
    created = 0
    skipped = 0

    # Fields tính toán — áp dụng cho tất cả group
    CALC_FIELDS = ("calc_mode", "weight", "x1", "y1", "x2", "y2")

    # Hardware fields theo group — cập nhật nếu firmware gửi kèm
    HARDWARE_FIELDS = {
        "rs485_1":  ("slave_id", "register_address", "function_code", "data_type", "register_order"),
        "rs485_2":  ("slave_id", "register_address", "function_code", "data_type", "register_order"),
        "tcp":      ("slave_id", "register_address", "function_code", "data_type", "register_order", "host", "port"),
        "iec62056": ("obis_code", "meter_address", "baudrate"),
    }

    # Firmware gửi "register" nhưng model lưu "register_address"
    FIELD_ALIAS = {"register": "register_address"}

    for group_name, group_data in payload.items():
        if group_name in ("source", "mode"):
            continue
        if group_name not in VALID_GROUPS:
            print(f"[LISTENER] Bỏ qua group không hợp lệ: {group_name}")
            continue
        if not isinstance(group_data, dict):
            continue

        hw_fields = HARDWARE_FIELDS.get(group_name, ())

        for channel_code, params in group_data.items():
            if not isinstance(params, dict):
                continue

            print(f"[LISTENER]   [{group_name}/{channel_code}] params={params}")
            sensor = _find_sensor(station, group_name, channel_code)

            if sensor is None:
                # Sensor chưa tồn tại → tự tạo mới
                print(f"[LISTENER]   → Chưa tồn tại, đang tạo mới...")
                sensor = _create_sensor(station, group_name, channel_code, params)
                if sensor is None:
                    print(f"[LISTENER]   → Không tạo được (thiếu dữ liệu bắt buộc)")
                    skipped += 1
                    continue
                created += 1
                print(f"[LISTENER] ✚ Tạo mới {group_name}/{sensor.channel_code}")
                # Sensor vừa tạo đã có đầy đủ data từ params, skip update
                continue

            changed = False
            changes = []

            # Cập nhật calc fields
            for field in CALC_FIELDS:
                if field in params:
                    new_val = _to_decimal(params[field]) if field != "calc_mode" else params[field]
                    old_val = getattr(sensor, field)
                    if old_val != new_val:
                        setattr(sensor, field, new_val)
                        changed = True
                        changes.append(f"{field}: {old_val} → {new_val}")

            # Cập nhật hardware fields
            for fw_key in hw_fields:
                model_field = FIELD_ALIAS.get(fw_key, fw_key)
                # Firmware có thể gửi "register" hoặc "register_address"
                fw_val = params.get(fw_key) if fw_key != "register_address" else params.get("register", params.get("register_address"))
                if fw_val is None:
                    continue
                if not hasattr(sensor, model_field):
                    continue
                old_val = getattr(sensor, model_field)
                if str(old_val) != str(fw_val):
                    setattr(sensor, model_field, fw_val)
                    changed = True
                    changes.append(f"{model_field}: {old_val} → {fw_val}")

            if changed:
                sensor.save()
                updated += 1
                print(f"[LISTENER] ✓ {group_name}/{channel_code}: {', '.join(changes)}")

    print(f"[LISTENER] Kết quả: created={created}, updated={updated}, skipped={skipped}")
    if created:
        logger.info("[%s] Tạo mới %d sensor config từ phần cứng", device_id, created)
    if updated:
        logger.info("[%s] Cập nhật %d sensor config từ phần cứng", device_id, updated)


# ── Xử lý ack từ firmware ──────────────────────────────

def _handle_ack(device_id, payload):
    """
    Xử lý station/{device_id}/ack:
    Firmware gửi về sau khi thực hiện lệnh thành công.

    Payload expected:
        {"ack": "<cmd_id_uuid>", "status": "ok"}

    Hành động:
        - Tìm RainfallResetLog theo cmd_id
        - Cập nhật status='acked', acked_at=now
    """
    logger.info("[%s] _handle_ack called, payload=%s", device_id, payload)
    from django.utils import timezone as dj_tz

    cmd_id_raw = payload.get("ack")
    status     = payload.get("status", "")

    if not cmd_id_raw:
        logger.warning("[%s] ack payload thiếu trường 'ack'", device_id)
        return

    if status != "ok":
        logger.warning("[%s] ack status không phải 'ok': %s", device_id, status)
        return

    try:
        import uuid
        cmd_id = uuid.UUID(str(cmd_id_raw))
    except (ValueError, AttributeError):
        logger.warning("[%s] ack cmd_id không hợp lệ: %s", device_id, cmd_id_raw)
        return

    try:
        from station.models.rainfall_reset import RainfallResetLog
        updated = RainfallResetLog.objects.filter(
            cmd_id=cmd_id,
            status=RainfallResetLog.STATUS_PENDING,
        ).update(
            status=RainfallResetLog.STATUS_ACKED,
            acked_at=dj_tz.now(),
        )
        if updated:
            logger.info("[%s] ✓ RainfallResetLog cmd_id=%s → acked", device_id, cmd_id)
            # Push WS để cập nhật UI ngay
            try:
                log = RainfallResetLog.objects.get(cmd_id=cmd_id)
                from station.event_push import push_rainfall_reset
                push_rainfall_reset(log.station_id, "acked", log.retry_count)
            except Exception:
                pass
        else:
            logger.debug("[%s] ack cmd_id=%s không tìm thấy log pending", device_id, cmd_id)
    except Exception:
        logger.exception("[%s] Lỗi cập nhật RainfallResetLog", device_id)


# ── MQTT callbacks ─────────────────────────────────────

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        logger.info("Kết nối MQTT broker thành công.")
        client.subscribe("station/#", qos=1)
        logger.info("Đã subscribe topic: station/#")
    else:
        logger.error("Kết nối MQTT thất bại, reason_code=%s", reason_code)


def on_message(client, userdata, msg):
    # Đóng kết nối DB cũ/hết hạn trước khi xử lý — tránh "MySQL server has gone away"
    from django.db import close_old_connections
    close_old_connections()

    topic = msg.topic
    raw = msg.payload.decode("utf-8", errors="replace").strip()
    try:
        payload = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        # Firmware cũ gửi plain string (vd: "online", "offline") trên /status
        suffix_check, _ = _parse_topic(topic)
        if suffix_check == "status" and raw:
            payload = {"status": raw}
            logger.debug("Plain-text status từ %s: %r → wrap thành JSON", topic, raw)
        else:
            logger.warning("Payload không phải JSON: %s | raw=%r", topic, raw[:200])
            return

    suffix, device_id = _parse_topic(topic)

    if suffix == "data":
        try:
            _handle_data(device_id, payload)
        except Exception:
            logger.exception("[%s] Lỗi xử lý data", device_id)

    elif suffix == "config":
        print(f"\n[LISTENER] ← CONFIG from {device_id}, source={payload.get('source')}, keys={list(payload.keys())}")
        try:
            _handle_config(device_id, payload)
        except Exception:
            logger.exception("[%s] Lỗi xử lý config", device_id)

    elif suffix == "status":
        logger.info("[%s] status: %s", device_id,
                    json.dumps(payload, ensure_ascii=False))
        try:
            _handle_status(device_id, payload)
        except Exception:
            logger.exception("[%s] Lỗi xử lý status", device_id)

    elif suffix == "ack":
        try:
            _handle_ack(device_id, payload)
        except Exception:
            logger.exception("[%s] Lỗi xử lý ack", device_id)

    else:
        logger.debug("Topic không xử lý: %s", topic)


def on_disconnect(client, userdata, flags, reason_code, properties):
    if reason_code != 0:
        logger.warning("Mất kết nối MQTT (reason_code=%s), sẽ tự reconnect...",
                        reason_code)


def start_listener():
    """Khởi chạy MQTT client — blocking, tự reconnect."""
    broker = getattr(settings, "MQTT_BROKER", "localhost")
    port = getattr(settings, "MQTT_PORT", 1883)
    user = getattr(settings, "MQTT_USER", "admin")
    password = getattr(settings, "MQTT_PASS", "")
    import socket
    import secrets
    configured_client_id = str(getattr(settings, "MQTT_CLIENT_ID", "") or "").strip()
    if configured_client_id:
        client_id = configured_client_id
    else:
        host = socket.gethostname().split(".")[0][:8] or "local"
        client_id = f"djls-{host}-{secrets.token_hex(3)}"

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=client_id,
        clean_session=True,
        protocol=mqtt.MQTTv311,
    )
    client.username_pw_set(user, password)
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect

    client.reconnect_delay_set(min_delay=1, max_delay=120)

    while True:
        try:
            logger.info("Đang kết nối MQTT broker %s:%s (client_id=%s) ...", broker, port, client_id)
            client.connect(broker, port, keepalive=60)
            client.loop_forever()
        except KeyboardInterrupt:
            logger.info("Dừng MQTT listener.")
            client.disconnect()
            break
        except Exception as e:
            logger.error("Lỗi MQTT: %s — thử lại sau 10s", e)
            time.sleep(10)
