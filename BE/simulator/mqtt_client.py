"""
MQTT client wrapper — mỗi trạm 1 instance.
Dùng paho-mqtt >= 2.0 (CallbackAPIVersion.VERSION2).
"""

import json
import random
import threading
import time
from datetime import datetime, timezone, timedelta

import paho.mqtt.client as mqtt

TZ_VN = timezone(timedelta(hours=7))


def _now_iso():
    return datetime.now(TZ_VN).isoformat(timespec="seconds")


def _calc_real(raw, sensor_cfg):
    mode = sensor_cfg.get("calc_mode", "weight")
    if mode == "weight":
        w = sensor_cfg.get("weight") or 1.0
        return round(raw * float(w), 4)
    elif mode == "interpolation_2point":
        x1 = float(sensor_cfg.get("x1") or 0)
        y1 = float(sensor_cfg.get("y1") or 0)
        x2 = float(sensor_cfg.get("x2") or 1)
        y2 = float(sensor_cfg.get("y2") or 1)
        if x2 == x1:
            return round(y1, 4)
        return round(y1 + (raw - x1) * (y2 - y1) / (x2 - x1), 4)
    return round(raw, 4)


class StationMQTTClient:
    """MQTT client cho 1 trạm giả lập."""

    def __init__(self, station_cfg, broker="localhost", port=1883,
                 on_log=None, on_status_change=None):
        self.station = station_cfg
        self.device_id = station_cfg["device_id"]
        self.broker = broker
        self.port = port

        # callbacks
        self._on_log = on_log  # fn(device_id, message)
        self._on_status_change = on_status_change  # fn(device_id, status)

        # state
        self.connected = False
        self.running = False
        self.interval = 60  # seconds (normal mode)
        self.debug_mode = station_cfg.get("debug_mode", False)
        self.DEBUG_INTERVAL = 2  # seconds khi debug on
        self._send_thread = None
        self._stop_event = threading.Event()

        # tracking: last sent payload + last received config
        self.last_payload = None
        self.last_payload_ts = None
        self.last_config = None
        self.last_config_ts = None
        self.send_count = 0
        self.config_count = 0

        # random walk state cho group tcp (channel_code → giá trị hiện tại)
        # khởi tạo từ raw_min của config nếu có, fallback về giá trị mặc định
        self._tcp_state: dict[str, float] = self._init_tcp_state()
        # walk params có thể thay đổi theo kịch bản (copy từ class var)
        self._tcp_walk_params: dict[str, tuple] = dict(self._TCP_WALK_PARAMS)
        self._rain_spike_prob: float = 0.05   # xác suất mưa spike mỗi chu kỳ
        self._rain_max: float = 5.0           # max mm khi spike
        self.scenario: str = "normal"         # kịch bản hiện tại

        # paho client
        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"sim-{self.device_id}",
        )
        self.client.username_pw_set(self.device_id, station_cfg["mqtt_password"])
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        self.client.on_subscribe = self._on_subscribe

    def _log(self, msg):
        if self._on_log:
            self._on_log(self.device_id, msg)

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        if rc == 0 or (hasattr(rc, 'value') and rc.value == 0):
            self.connected = True
            self._log("MQTT connected")
            if self._on_status_change:
                self._on_status_change(self.device_id, "online")
            # subscribe config + status
            r1, _ = client.subscribe(f"station/{self.device_id}/config", qos=1)
            r2, _ = client.subscribe(f"station/{self.device_id}/status", qos=1)
            self._log(f"Subscribed config(rc={r1}) status(rc={r2})")
            # publish online
            client.publish(
                f"station/{self.device_id}/status",
                json.dumps({"status": "online", "ts": _now_iso()}),
                qos=1,
            )
        else:
            self._log(f"Connect failed: rc={rc}")

    def _on_disconnect(self, client, userdata, flags, rc, properties=None):
        self.connected = False
        self._log(f"MQTT disconnected (rc={rc})")
        if self._on_status_change:
            self._on_status_change(self.device_id, "offline")

    def _on_subscribe(self, client, userdata, mid, reason_codes, properties=None):
        """Log kết quả subscribe từ broker (granted QoS hoặc reject)."""
        for i, rc in enumerate(reason_codes):
            granted = getattr(rc, 'value', rc) if hasattr(rc, 'value') else rc
            if granted >= 128:
                self._log(f"SUBSCRIBE REJECTED mid={mid} idx={i} rc={granted}")
            else:
                self._log(f"SUBSCRIBE OK mid={mid} idx={i} granted_qos={granted}")

    def _on_message(self, client, userdata, msg):
        topic = msg.topic
        self._log(f"MSG ← {topic} ({len(msg.payload)}B)")
        try:
            payload = json.loads(msg.payload.decode())
        except Exception:
            self._log(f"Bad payload on {topic}")
            return

        if topic.endswith("/config"):
            self._handle_config(payload)
        elif topic.endswith("/status"):
            if payload.get("ping"):
                # auto pong
                client.publish(
                    f"station/{self.device_id}/status",
                    json.dumps({"pong": True, "ts": _now_iso()}),
                    qos=1,
                )
                self._log("PONG sent")

    def _handle_config(self, payload):
        # Bỏ qua message do device gửi
        if payload.get("source") == "device":
            return

        self.last_config = payload
        self.last_config_ts = _now_iso()
        self.config_count += 1
        self._log(f"CONFIG #{self.config_count} received")

        # update debug mode
        if "mode" in payload and "debug" in payload["mode"]:
            debug = payload["mode"]["debug"]
            prev = self.debug_mode
            self.debug_mode = debug
            self.station["debug_mode"] = debug
            if debug and not prev:
                self._log(f"  → DEBUG ON — interval {self.DEBUG_INTERVAL}s")
            elif not debug and prev:
                self._log(f"  → DEBUG OFF — interval {self.interval}s")
            else:
                self._log(f"  → debug_mode = {debug}")

        # update sensor params
        sensors = self.station.get("sensors", {})
        updated = []
        for group_name, group_cfg in payload.items():
            if group_name in ("source", "mode"):
                continue
            if not isinstance(group_cfg, dict):
                continue
            if group_name in sensors:
                for ch_code, params in group_cfg.items():
                    if not isinstance(params, dict):
                        continue
                    for s in sensors[group_name]:
                        if s["channel_code"] == ch_code:
                            changes = []
                            for key in ("calc_mode", "weight", "x1", "y1", "x2", "y2"):
                                if key in params and s.get(key) != params[key]:
                                    s[key] = params[key]
                                    changes.append(f"{key}={params[key]}")
                            if changes:
                                updated.append(f"{group_name}/{ch_code}: {', '.join(changes)}")
        if updated:
            for u in updated:
                self._log(f"  → {u}")
        else:
            self._log("  → no sensor changes")

    # ── TCP walk params: channel_code → (step_std, min, max, default_init) ──────
    _TCP_WALK_PARAMS: dict[str, tuple] = {
        "V1": (0.05,  942.0,  973.25, 958.0),   # Z_ho — m
        "V2": (0.01,  0.0,    0.6,    0.2),      # A_XTT — độ mở van
        "V3": (0.0,   0.0,    50.0,   0.0),      # Mưa_1 — mm (spike riêng)
        "V4": (0.02,  932.0,  945.0,  938.0),    # Z_haluu — m (phải < V1)
        "V5": (0.3,   0.0,    9.4,    7.5),      # P_H1 — MW
        "V6": (0.3,   0.0,    9.4,    7.0),      # P_H2 — MW
        "V7": (0.0,   0.0,    50.0,   0.0),      # Mưa_2 — mm (spike riêng)
    }

    def _init_tcp_state(self) -> dict:
        """Khởi tạo giá trị ban đầu cho TCP sensors từ config hoặc default."""
        state = {}
        tcp_sensors = self.station.get("sensors", {}).get("tcp", [])
        for s in tcp_sensors:
            code = s["channel_code"]
            if code in self._TCP_WALK_PARAMS:
                _, lo, hi, default = self._TCP_WALK_PARAMS[code]
                # Dùng giữa dải nếu config có raw_min/raw_max, không thì dùng default
                init = s.get("raw_min", default)
                state[code] = max(lo, min(hi, float(init)))
            else:
                state[code] = float(s.get("raw_min", 0))
        # Đảm bảo V4 < V1 ngay từ đầu
        if "V1" in state and "V4" in state:
            state["V4"] = min(state["V4"], state["V1"] - 10)
        return state

    def _build_payload(self):
        """Build MQTT data payload from active sensors."""
        payload = {}
        sensors = self.station.get("sensors", {})
        for group_name, sensor_list in sensors.items():
            active = [s for s in sensor_list if s.get("is_active")]
            if not active:
                continue
            group = {"ts": _now_iso()}

            if group_name == "tcp":
                # TCP: random walk — raw == real (weight=1, float)
                for s in active:
                    code = s["channel_code"]
                    val = self._next_tcp_value(code)
                    group[code] = {"raw": val, "real": val}
            else:
                # Các group khác: giữ logic cũ (random.randint + _calc_real)
                for s in active:
                    raw_min = s.get("raw_min", 0)
                    raw_max = s.get("raw_max", 4095)
                    raw = random.randint(int(raw_min), int(raw_max))
                    real = _calc_real(raw, s)
                    group[s["channel_code"]] = {"raw": raw, "real": real}

            payload[group_name] = group
        payload["ingest_type"] = "realtime"
        return payload

    def _next_tcp_value(self, code: str) -> float:
        """Tính giá trị tiếp theo cho 1 TCP sensor theo random walk."""
        if code not in self._tcp_walk_params:
            return self._tcp_state.get(code, 0.0)

        std, lo, hi, _ = self._tcp_walk_params[code]

        # Mưa: spike theo xác suất + max của kịch bản
        if code in ("V3", "V7"):
            val = round(random.uniform(0, self._rain_max), 2) if random.random() < self._rain_spike_prob else 0.0
            self._tcp_state[code] = val
            return val

        prev = self._tcp_state.get(code, (lo + hi) / 2)
        val = prev + random.gauss(0, std)
        val = max(lo, min(hi, val))

        # V4 (Z_haluu) phải luôn < V1 (Z_ho) ít nhất 10m
        if code == "V4" and "V1" in self._tcp_state:
            val = min(val, self._tcp_state["V1"] - 10)
            val = max(lo, val)

        val = round(val, 4)
        self._tcp_state[code] = val
        return val

    # ── Scenarios ─────────────────────────────────────────────────────
    # Định nghĩa: code → (step_std, min, max, init)
    _SCENARIOS: dict[str, dict] = {
        "normal": {
            "V1": (0.05,  942.0,  973.25, 958.0),
            "V2": (0.01,  0.0,    0.6,    0.2),
            "V3": (0.0,   0.0,    50.0,   0.0),
            "V4": (0.02,  932.0,  945.0,  938.0),
            "V5": (0.3,   0.0,    9.4,    7.5),
            "V6": (0.3,   0.0,    9.4,    7.0),
            "V7": (0.0,   0.0,    50.0,   0.0),
            "_rain_spike_prob": 0.05,
            "_rain_max": 5.0,
        },
        "flood": {
            # Z tăng nhanh từ 952 lên vùng 970+
            "V1": (0.2,   942.0,  973.25, 952.0),
            # Van mở dần, giữ trong 0.1–0.5
            "V2": (0.02,  0.1,    0.5,    0.3),
            "V3": (0.0,   0.0,    20.0,   0.0),
            "V4": (0.05,  932.0,  945.0,  940.0),
            "V5": (0.2,   0.0,    9.4,    8.5),
            "V6": (0.2,   0.0,    9.4,    8.0),
            "V7": (0.0,   0.0,    20.0,   0.0),
            "_rain_spike_prob": 0.30,
            "_rain_max": 20.0,
        },
        "spill": {
            # Z nằm trong vùng tràn 970–973.25
            "V1": (0.03,  970.0,  973.25, 971.0),
            # Van mở rộng 0.3–0.6
            "V2": (0.01,  0.3,    0.6,    0.5),
            "V3": (0.0,   0.0,    30.0,   0.0),
            "V4": (0.03,  932.0,  945.0,  942.0),
            "V5": (0.15,  0.0,    9.4,    9.0),
            "V6": (0.15,  0.0,    9.4,    8.5),
            "V7": (0.0,   0.0,    30.0,   0.0),
            "_rain_spike_prob": 0.50,
            "_rain_max": 30.0,
        },
    }

    def set_scenario(self, name: str) -> bool:
        """Chuyển kịch bản giả lập. Trả True nếu hợp lệ."""
        if name not in self._SCENARIOS:
            return False
        sc = self._SCENARIOS[name]
        self.scenario = name
        self._rain_spike_prob = sc["_rain_spike_prob"]
        self._rain_max = sc["_rain_max"]
        # Cập nhật walk params và reset state về init của kịch bản
        for code, params in sc.items():
            if code.startswith("_"):
                continue
            self._tcp_walk_params[code] = params
            _, lo, hi, init = params
            self._tcp_state[code] = max(lo, min(hi, init))
        # Đảm bảo V4 < V1
        if "V1" in self._tcp_state and "V4" in self._tcp_state:
            self._tcp_state["V4"] = min(self._tcp_state["V4"],
                                        self._tcp_state["V1"] - 10)
        self._log(f"SCENARIO → {name}")
        return True

    def start(self):
        if self.running:
            return
        self.running = True
        self._stop_event.clear()
        try:
            self.client.connect(self.broker, self.port, keepalive=60)
            self.client.loop_start()
            self._send_thread = threading.Thread(target=self._send_loop, daemon=True)
            self._send_thread.start()
            self._log("Starting...")
        except Exception as e:
            self.running = False
            self._log(f"Connect error: {e}")

    def stop(self):
        if not self.running:
            return
        self.running = False
        self._stop_event.set()
        if self.connected:
            try:
                self.client.publish(
                    f"station/{self.device_id}/status",
                    json.dumps({"status": "offline", "ts": _now_iso()}),
                    qos=1,
                )
            except Exception:
                pass
        self.client.loop_stop()
        self.client.disconnect()
        self._log("Stopped")

    def send_once(self):
        """Gửi 1 lần ngay lập tức."""
        if not self.connected:
            self._log("Not connected!")
            return
        payload = self._build_payload()
        if not payload:
            self._log("No active sensors")
            return
        topic = f"station/{self.device_id}/data"
        data = json.dumps(payload, ensure_ascii=False)
        self.client.publish(topic, data, qos=1)
        self.last_payload = payload
        self.last_payload_ts = _now_iso()
        self.send_count += 1
        self._log(f"SENT #{self.send_count} {len(data)}B → {topic}")

    @property
    def effective_interval(self):
        """Debug mode → 2s, bình thường → self.interval."""
        return self.DEBUG_INTERVAL if self.debug_mode else self.interval

    def _send_loop(self):
        while not self._stop_event.is_set():
            self._stop_event.wait(self.effective_interval)
            if self._stop_event.is_set():
                break
            if self.connected:
                self.send_once()

    def update_sensor(self, group, channel_code, updates):
        """Cập nhật config 1 sensor."""
        sensors = self.station.get("sensors", {})
        if group in sensors:
            for s in sensors[group]:
                if s["channel_code"] == channel_code:
                    s.update(updates)
                    return True
        return False

    def add_sensor(self, group, sensor_cfg):
        """Thêm sensor vào group."""
        sensors = self.station.get("sensors", {})
        if group in sensors:
            sensors[group].append(sensor_cfg)
            return True
        return False

    def remove_sensor(self, group, channel_code):
        """Xóa sensor khỏi group."""
        sensors = self.station.get("sensors", {})
        if group in sensors:
            sensors[group] = [s for s in sensors[group]
                              if s["channel_code"] != channel_code]
            return True
        return False

    def publish_config(self):
        """Publish config hiện tại lên server qua MQTT topic config."""
        if not self.connected:
            self._log("Cannot push config: not connected")
            return False
        topic = f"station/{self.device_id}/config"
        payload = {"source": "device"}
        sensors = self.station.get("sensors", {})
        for group_name, sensor_list in sensors.items():
            group = {}
            for s in sensor_list:
                ch = s["channel_code"]
                cfg = {
                    "calc_mode": s.get("calc_mode", "weight"),
                    "weight": s.get("weight"),
                    "x1": s.get("x1"), "y1": s.get("y1"),
                    "x2": s.get("x2"), "y2": s.get("y2"),
                    "is_active": s.get("is_active", True),
                }
                group[ch] = cfg
            if group:
                payload[group_name] = group
        data = json.dumps(payload, ensure_ascii=False)
        self.client.publish(topic, data, qos=1)
        self._log(f"CONFIG PUSHED → {topic} ({len(data)}B)")
        return True

    def get_state(self):
        return {
            "device_id": self.device_id,
            "name": self.station["name"],
            "connected": self.connected,
            "running": self.running,
            "interval": self.interval,
            "debug_mode": self.debug_mode,
            "effective_interval": self.effective_interval,
            "sensors": self.station.get("sensors", {}),
            "last_payload": self.last_payload,
            "last_payload_ts": self.last_payload_ts,
            "last_config": self.last_config,
            "last_config_ts": self.last_config_ts,
            "send_count": self.send_count,
            "config_count": self.config_count,
            "scenario": self.scenario,
            "tcp_state": dict(self._tcp_state),
        }
