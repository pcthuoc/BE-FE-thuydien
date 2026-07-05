"""
MQTT Config Publisher — build config payload từ DB và publish xuống trạm.

Topic: station/{device_id}/config
Hướng: Server → Trạm (push config)
       Trạm → Server (báo config hiện tại) — xử lý ở listener.py
"""

import json
import logging
import secrets
import threading
import time

import paho.mqtt.client as mqtt
from django.conf import settings

logger = logging.getLogger("mqtt_service")


def build_station_config(station):
    """
    Đọc tất cả sensor config từ DB, build payload JSON theo spec.
    Chỉ gửi sensor đang active (is_active=True).

    Return dict payload, VD:
    {
        "source": "server",
        "mode": {"debug": true},
        "analog": {"A1": {"calc_mode": "weight", "weight": 0.012, ...}},
        ...
    }
    """
    payload = {
        "source": "server",
        "mode": {"debug": station.debug_mode},
    }

    def _sensor_fields(sensor):
        """Trích calc fields chung từ AbstractSensorConfig."""
        return {
            "calc_mode": sensor.calc_mode,
            "weight": float(sensor.weight) if sensor.weight is not None else None,
            "x1": float(sensor.x1) if sensor.x1 is not None else None,
            "y1": float(sensor.y1) if sensor.y1 is not None else None,
            "x2": float(sensor.x2) if sensor.x2 is not None else None,
            "y2": float(sensor.y2) if sensor.y2 is not None else None,
        }

    # Analog (A1..A8)
    analog = {}
    for ch in station.analog_channels.filter(is_active=True):
        analog[ch.channel_code] = _sensor_fields(ch)
    if analog:
        payload["analog"] = analog

    # Encoder (E1, E2)
    encoder = {}
    for ch in station.encoder_channels.filter(is_active=True):
        encoder[ch.channel_code] = _sensor_fields(ch)
    if encoder:
        payload["encoder"] = encoder

    # Digital Input (DI1)
    di = {}
    for ch in station.digital_inputs.filter(is_active=True):
        di[ch.channel_code] = _sensor_fields(ch)
    if di:
        payload["di"] = di

    # RS485 Bus 1
    rs485_1 = {}
    for s in station.rs485_bus1_sensors.filter(is_active=True):
        ch_code = s.channel_code or f"V{s.pk}"
        rs485_1[ch_code] = {
            **_sensor_fields(s),
            "slave_id": s.slave_id,
            "register": s.register_address,
            "function_code": s.function_code,
            "data_type": s.data_type,
            "register_order": s.register_order,
        }
    if rs485_1:
        payload["rs485_1"] = rs485_1

    # RS485 Bus 2
    rs485_2 = {}
    for s in station.rs485_bus2_sensors.filter(is_active=True):
        ch_code = s.channel_code or f"V{s.pk}"
        rs485_2[ch_code] = {
            **_sensor_fields(s),
            "slave_id": s.slave_id,
            "register": s.register_address,
            "function_code": s.function_code,
            "data_type": s.data_type,
            "register_order": s.register_order,
        }
    if rs485_2:
        payload["rs485_2"] = rs485_2

    # Modbus TCP
    tcp = {}
    for s in station.modbus_tcp_sensors.filter(is_active=True):
        ch_code = s.channel_code or f"V{s.pk}"
        tcp[ch_code] = {
            **_sensor_fields(s),
            "slave_id": s.slave_id,
            "register": s.register_address,
            "function_code": s.function_code,
            "data_type": s.data_type,
            "register_order": s.register_order,
            "host": s.host,
            "port": s.port,
        }
    if tcp:
        payload["tcp"] = tcp

    # IEC 62056
    iec = {}
    for s in station.iec62056_sensors.filter(is_active=True):
        ch_code = s.channel_code or f"V{s.pk}"
        iec[ch_code] = {
            **_sensor_fields(s),
            "obis_code": s.obis_code,
            "meter_address": s.meter_address,
            "baudrate": s.baudrate,
        }
    if iec:
        payload["iec62056"] = iec

    return payload


def publish_config(device_id, payload, timeout=5):
    """
    Publish config payload lên station/{device_id}/config qua MQTT.
    Tạo client tạm, publish, disconnect.
    Return True nếu publish thành công.
    """
    broker = getattr(settings, "MQTT_BROKER", "localhost")
    port = getattr(settings, "MQTT_PORT", 1883)
    user = getattr(settings, "MQTT_USER", "admin")
    password = getattr(settings, "MQTT_PASS", "")

    topic = f"station/{device_id}/config"
    data = json.dumps(payload, ensure_ascii=False)

    event = threading.Event()
    result = {"ok": False}

    def on_connect(client, userdata, flags, reason_code, properties):
        print(f"[CONFIG_PUBLISHER] on_connect rc={reason_code}")
        if reason_code == 0:
            print(f"[CONFIG_PUBLISHER] Publishing to {topic} ({len(data)}B)")
            print(f"[CONFIG_PUBLISHER] data: {data[:500]}")
            info = client.publish(topic, data, qos=1)
            info.wait_for_publish(timeout=timeout)
            result["ok"] = True
            print(f"[CONFIG_PUBLISHER] Publish OK")
            # Cho broker đủ thời gian relay tới subscribers trước khi disconnect
            time.sleep(0.5)
        else:
            print(f"[CONFIG_PUBLISHER] Connect FAILED rc={reason_code}")
            logger.error("Config publish: kết nối thất bại, rc=%s", reason_code)
        event.set()

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"django-config-pub-{secrets.token_hex(4)}",
        clean_session=True,
        protocol=mqtt.MQTTv311,
    )
    client.username_pw_set(user, password)
    client.on_connect = on_connect

    try:
        client.connect(broker, port, keepalive=10)
        client.loop_start()
        event.wait(timeout=timeout)
    except Exception as e:
        logger.error("Config publish lỗi: %s", e)
    finally:
        client.loop_stop()
        client.disconnect()

    if result["ok"]:
        logger.info("[%s] Đã publish config → %s", device_id, topic)
    else:
        logger.error("[%s] Publish config thất bại", device_id)

    return result["ok"]


def push_station_config(station):
    """
    Tiện ích: build config từ DB + publish xuống trạm.
    Gọi hàm này sau khi admin save config trên UI.
    Chạy trong background thread để không block HTTP response.
    """
    payload = build_station_config(station)
    device_id = station.device_id
    print(f"\n{'='*60}")
    print(f"[CONFIG_PUBLISHER] push_station_config called")
    print(f"  device_id: {device_id}")
    print(f"  debug_mode: {station.debug_mode}")
    print(f"  payload mode: {payload.get('mode')}")
    print(f"  payload keys: {list(payload.keys())}")
    print(f"{'='*60}\n")
    t = threading.Thread(target=publish_config, args=(device_id, payload), daemon=True)
    t.start()
    return True


def send_cmd(device_id, cmd_payload, timeout=5):
    """
    Publish lệnh điều khiển xuống firmware qua topic station/{device_id}/cmd.

    cmd_payload examples:
        {"cmd": "reset"}
        {"cmd": "set_wifi", "ssid": "MyNet", "password": "secret"}
        {"cmd": "set_mqtt", "host": "192.168.1.1", "port": 1883}
    """
    broker = getattr(settings, "MQTT_BROKER", "localhost")
    port = getattr(settings, "MQTT_PORT", 1883)
    user = getattr(settings, "MQTT_USER", "admin")
    password = getattr(settings, "MQTT_PASS", "")

    topic = f"station/{device_id}/cmd"
    data = json.dumps(cmd_payload, ensure_ascii=False)

    event = threading.Event()
    result = {"ok": False}

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            info = client.publish(topic, data, qos=1)
            info.wait_for_publish(timeout=timeout)
            result["ok"] = True
        event.set()

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"django-cmd-{secrets.token_hex(4)}",
        clean_session=True,
        protocol=mqtt.MQTTv311,
    )
    client.username_pw_set(user, password)
    client.on_connect = on_connect

    try:
        client.connect(broker, port, keepalive=10)
        client.loop_start()
        event.wait(timeout=timeout)
    except Exception as e:
        logger.error("send_cmd lỗi: %s", e)
    finally:
        client.loop_stop()
        client.disconnect()

    if result["ok"]:
        logger.info("[%s] cmd → %s | payload: %s", device_id, cmd_payload.get("cmd"), json.dumps(cmd_payload, ensure_ascii=False))
    else:
        logger.error("[%s] send_cmd thất bại: %s", device_id, cmd_payload)

    return result["ok"]
