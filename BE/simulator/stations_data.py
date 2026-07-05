"""
Load config trạm từ file JSON.
Sửa station_config.json để thay đổi cấu hình sensor.
"""

import json
import os

_DIR = os.path.dirname(os.path.abspath(__file__))
_CONFIG_FILE = os.path.join(_DIR, "station_config.json")
_BROKER_FILE = os.path.join(_DIR, "broker_config.json")

# Danh sách tất cả file config trạm — trạm đầu tiên là primary hiển thị trên UI
_STATION_FILES = [
    "station_14ZL9BZG2H.json",
    "station_config.json",
]


def load_station():
    """Đọc station_config.json → trả về config (giữ format cũ)."""
    with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    return cfg


def save_station(cfg):
    """Ghi config trạm ra JSON."""
    with open(_CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def load_broker():
    """Đọc broker_config.json, fallback về env / default."""
    if os.path.exists(_BROKER_FILE):
        with open(_BROKER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "broker": os.environ.get("MQTT_BROKER", "localhost"),
        "port": int(os.environ.get("MQTT_PORT", 1883)),
    }


def save_broker(broker, port):
    """Ghi broker config ra JSON."""
    with open(_BROKER_FILE, "w", encoding="utf-8") as f:
        json.dump({"broker": broker, "port": port}, f, indent=2)


STATIONS = [load_station()]


def load_all_stations() -> list:
    """Đọc tất cả file config trạm. Trạm đầu tiên trong _STATION_FILES là primary."""
    result = []
    for fname in _STATION_FILES:
        fpath = os.path.join(_DIR, fname)
        if os.path.exists(fpath):
            with open(fpath, "r", encoding="utf-8") as f:
                result.append(json.load(f))
    return result
