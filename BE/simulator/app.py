"""
Flask MQTT Station Simulator.
Chạy: python simulator/app.py
"""

import copy
import json
import os
import threading
from collections import deque

from flask import Flask, render_template, request, jsonify

from mqtt_client import StationMQTTClient
from stations_data import load_all_stations, save_station, load_broker, save_broker

STATIONS = load_all_stations()

app = Flask(__name__)

# ── Config ──────────────────────────────────────────────
_broker_cfg = load_broker()
MQTT_BROKER = _broker_cfg["broker"]
MQTT_PORT = _broker_cfg["port"]

# ── State ───────────────────────────────────────────────
clients: dict[str, StationMQTTClient] = {}   # device_id → client
logs: dict[str, deque] = {}                   # device_id → deque(maxlen)
global_logs: deque = deque(maxlen=500)
lock = threading.Lock()


def _on_log(device_id, message):
    from datetime import datetime, timezone, timedelta
    ts = datetime.now(timezone(timedelta(hours=7))).strftime("%H:%M:%S")
    entry = f"[{ts}] {device_id[:6]}… {message}"
    with lock:
        if device_id in logs:
            logs[device_id].append(entry)
        global_logs.append(entry)


def _on_status_change(device_id, status):
    _on_log(device_id, f"Status → {status}")


def _init_clients():
    for st in STATIONS:
        did = st["device_id"]
        cfg = copy.deepcopy(st)
        c = StationMQTTClient(
            cfg,
            broker=MQTT_BROKER,
            port=MQTT_PORT,
            on_log=_on_log,
            on_status_change=_on_status_change,
        )
        clients[did] = c
        logs[did] = deque(maxlen=200)


_init_clients()


# ── Routes ──────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html", stations=STATIONS,
                           broker=MQTT_BROKER, port=MQTT_PORT)


@app.route("/api/status")
def api_status():
    """Trả state tất cả trạm + logs."""
    result = []
    for st in STATIONS:
        did = st["device_id"]
        c = clients.get(did)
        if c:
            state = c.get_state()
        else:
            state = {"device_id": did, "name": st["name"],
                     "connected": False, "running": False}
        with lock:
            state["logs"] = list(logs.get(did, []))[-30:]
        result.append(state)
    with lock:
        gl = list(global_logs)[-50:]
    return jsonify({"stations": result, "global_logs": gl})


@app.route("/api/start/<device_id>", methods=["POST"])
def api_start(device_id):
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    c.start()
    return jsonify({"ok": True})


@app.route("/api/stop/<device_id>", methods=["POST"])
def api_stop(device_id):
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    c.stop()
    return jsonify({"ok": True})


@app.route("/api/start-all", methods=["POST"])
def api_start_all():
    for c in clients.values():
        c.start()
    return jsonify({"ok": True})


@app.route("/api/stop-all", methods=["POST"])
def api_stop_all():
    for c in clients.values():
        c.stop()
    return jsonify({"ok": True})


@app.route("/api/send-once/<device_id>", methods=["POST"])
def api_send_once(device_id):
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    c.send_once()
    return jsonify({"ok": True})


@app.route("/api/interval/<device_id>", methods=["POST"])
def api_interval(device_id):
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    val = request.json.get("interval", 5)
    val = max(1, min(60, int(val)))
    c.interval = val
    return jsonify({"ok": True, "interval": val})


@app.route("/api/sensor/<device_id>", methods=["POST"])
def api_update_sensor(device_id):
    """Cập nhật 1 sensor config."""
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    data = request.json
    group = data.get("group")
    channel_code = data.get("channel_code")
    updates = {}
    for key in ("is_active", "calc_mode", "weight", "x1", "y1", "x2", "y2",
                "raw_min", "raw_max", "unit"):
        if key in data:
            updates[key] = data[key]
    ok = c.update_sensor(group, channel_code, updates)
    if ok:
        save_station(c.station)
    return jsonify({"ok": ok})


@app.route("/api/sensor/<device_id>/add", methods=["POST"])
def api_add_sensor(device_id):
    """Thêm sensor mới (cho rs485, tcp, iec62056)."""
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    data = request.json
    group = data.get("group")
    sensor_cfg = {
        "channel_code": data.get("channel_code", "1:0"),
        "is_active": True,
        "unit": data.get("unit", ""),
        "calc_mode": "weight",
        "weight": 1.0,
        "x1": None, "y1": None, "x2": None, "y2": None,
        "raw_min": data.get("raw_min", 0),
        "raw_max": data.get("raw_max", 10000),
    }
    ok = c.add_sensor(group, sensor_cfg)
    if ok:
        save_station(c.station)
    return jsonify({"ok": ok})


@app.route("/api/sensor/<device_id>/remove", methods=["POST"])
def api_remove_sensor(device_id):
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    data = request.json
    ok = c.remove_sensor(data.get("group"), data.get("channel_code"))
    if ok:
        save_station(c.station)
    return jsonify({"ok": ok})


@app.route("/api/push-config/<device_id>", methods=["POST"])
def api_push_config(device_id):
    """Device gửi config hiện tại lên server qua MQTT."""
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    if not c.connected:
        return jsonify({"error": "Not connected"}), 400
    ok = c.publish_config()
    return jsonify({"ok": ok})


@app.route("/api/scenario/<device_id>", methods=["POST"])
def api_scenario(device_id):
    """Chuyển kịch bản giả lập TCP: normal | flood | spill."""
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    name = request.json.get("scenario", "normal")
    ok = c.set_scenario(name)
    if not ok:
        return jsonify({"error": f"Scenario '{name}' không hợp lệ"}), 400
    return jsonify({"ok": True, "scenario": name})


@app.route("/api/mqtt-auth/<device_id>", methods=["POST"])
def api_mqtt_auth(device_id):
    """Cập nhật MQTT user/pass cho trạm → lưu JSON (cần restart trạm)."""
    c = clients.get(device_id)
    if not c:
        return jsonify({"error": "Not found"}), 404
    data = request.json
    new_user = data.get("mqtt_user", "").strip()
    new_pass = data.get("mqtt_password", "").strip()
    if not new_user or not new_pass:
        return jsonify({"error": "user and password required"}), 400
    # update station config
    c.station["device_id"] = new_user
    c.station["mqtt_password"] = new_pass
    c.device_id = new_user
    c.client.username_pw_set(new_user, new_pass)
    save_station(c.station)
    return jsonify({"ok": True, "note": "Restart station to apply"})


@app.route("/api/broker", methods=["POST"])
def api_set_broker():
    """Cập nhật broker config → lưu file, cập nhật clients."""
    global MQTT_BROKER, MQTT_PORT
    data = request.json
    MQTT_BROKER = data.get("broker", MQTT_BROKER)
    MQTT_PORT = int(data.get("port", MQTT_PORT))
    save_broker(MQTT_BROKER, MQTT_PORT)
    # update all clients
    for c in clients.values():
        c.broker = MQTT_BROKER
        c.port = MQTT_PORT
    return jsonify({"ok": True, "broker": MQTT_BROKER, "port": MQTT_PORT})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5555, debug=False)
