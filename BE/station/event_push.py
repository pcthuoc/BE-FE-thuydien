"""
station/event_push.py

Helper để đẩy data từ BE lên FE qua Django Channels.
Dùng được ở bất kỳ đâu: MQTT listener, views, signals, management commands.

Usage:
    from station.event_push import push_station_data, push_station_status

    # Gửi data sensor tới tất cả browser đang xem dashboard
    push_station_data(station_id=5, data={"muc_nuoc": 12.5, "luu_luong": 3.2})

    # Gửi cập nhật trạng thái online/offline
    push_station_status(station_id=5, status="online")
"""

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def push_station_data(station_id, data):
    """Broadcast sensor data tới group global + group riêng của trạm."""
    channel_layer = get_channel_layer()
    payload = {
        "type": "sensor_data",
        "station_id": station_id,
        "data": data,
    }
    send = async_to_sync(channel_layer.group_send)
    # Gửi tới group riêng của trạm
    send(f"station_{station_id}", {"type": "station.data", "payload": payload})
    # Gửi tới group tổng (dashboard tổng quan)
    send("station_updates", {"type": "station.data", "payload": payload})


def push_station_status(station_id, status, device_id="", name=""):
    """Broadcast thay đổi trạng thái trạm."""
    channel_layer = get_channel_layer()
    payload = {
        "type": "station_status",
        "station_id": station_id,
        "device_id": device_id,
        "name": name,
        "status": status,
    }
    send = async_to_sync(channel_layer.group_send)
    send(f"station_{station_id}", {"type": "station.status", "payload": payload})
    send("station_updates", {"type": "station.status", "payload": payload})


def push_station_alert(station_id, message, level="warning"):
    """Broadcast cảnh báo."""
    channel_layer = get_channel_layer()
    payload = {
        "type": "station_alert",
        "station_id": station_id,
        "message": message,
        "level": level,
    }
    send = async_to_sync(channel_layer.group_send)
    send(f"station_{station_id}", {"type": "station.alert", "payload": payload})
    send("station_updates", {"type": "station.alert", "payload": payload})


def push_ota_log(station_id, message, ota_status="", ota_progress=0, fw_version=""):
    """Broadcast OTA progress log tới console trên workbench."""
    channel_layer = get_channel_layer()
    payload = {
        "type": "ota_log",
        "station_id": station_id,
        "message": message,
        "ota_status": ota_status,
        "ota_progress": ota_progress,
        "fw_version": fw_version,
    }
    send = async_to_sync(channel_layer.group_send)
    send(f"station_{station_id}", {"type": "station.ota", "payload": payload})


def push_rainfall_reset(station_id, status, retry_count=0):
    """
    Broadcast trạng thái reset cảm biến mưa tới trang project-settings.
    status: 'pending' | 'acked' | 'failed'
    """
    channel_layer = get_channel_layer()
    payload = {
        "type": "rainfall_reset",
        "station_id": station_id,
        "status": status,
        "retry_count": retry_count,
    }
    send = async_to_sync(channel_layer.group_send)
    send("station_updates", {"type": "station.rainfall_reset", "payload": payload})
