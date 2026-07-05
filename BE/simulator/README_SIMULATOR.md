# Hướng dẫn giả lập dữ liệu cảm biến — Trạm 14ZL9BZG2H

## Thông tin trạm giả lập

| Field | Giá trị |
|-------|---------|
| device_id | `14ZL9BZG2H` |
| Channel type | `tcp` |
| Giao thức | Modbus TCP — FLOAT32 BE (ABCD) |
| calc_mode | `weight = None` → real = raw × 1.0 → **raw == real** |

---

## Bảng cấu hình sensor & dải giả lập

| Code | Tên sensor | Đơn vị | Min hợp lệ | Max hợp lệ | Giá trị khởi đầu | Bước thay đổi/chu kỳ | Bảng nội suy phụ thuộc |
|------|-----------|--------|-----------|-----------|-----------------|---------------------|----------------------|
| V1 | Đo mực nước thượng lưu | m | **942.0** | **973.25** | 958.0 | ±0.05 (random walk) | ZV (V_ho), ZAQ_4 (Q_XTT), FFZQ (Q_tran khi ≥970) |
| V2 | Đo độ mở van xả | — | **0.0** | **0.6** | 0.2 | ±0.01 (random walk) | ZAQ_4 (Q_XTT_xa, Q_XTT_tt) |
| V3 | Đo lượng mưa 01 | mm | 0.0 | 50.0 | 0.0 | 0 hoặc spike ngẫu nhiên 0–5 | — (direct) |
| V4 | Đo mực nước hạ lưu | m | 932.0 | 945.0 | 938.0 | ±0.02 (random walk) | — (direct), cần < V1 |
| V5 | Công suất tổ máy 1 | MW | **0.0** | **9.4** | 7.5 | ±0.3 (random walk) | HPQ_2 (Q_H1) |
| V6 | Công suất tổ máy 2 | MW | **0.0** | **9.4** | 7.0 | ±0.3 (random walk) | HPQ_2 (Q_H2) |
| V7 | Đo lượng mưa 02 | mm | 0.0 | 50.0 | 0.0 | 0 hoặc spike ngẫu nhiên 0–5 | — (direct) |

> **Dải in đậm** = giới hạn cứng từ bảng nội suy — vượt ra ngoài engine trả `None`, không ghi `CalculatedReading`.

---

## Tại sao không random bừa?

### V1 — Z_ho (mực nước thượng lưu)
- ZAQ_4 chỉ nội suy được **942–973.25 m** → ngoài khoảng này `Q_XTT = None`
- FFZQ chỉ hoạt động khi **Z ≥ 970 m** (ngưỡng tràn) → Z < 970 là bình thường, Q_tran_td = None hợp lệ
- ZV hoạt động từ 933–975 m, nhưng bị giới hạn bởi ZAQ_4

### V2 — A_XTT (độ mở van)
- ZAQ_4 nội suy **0.0–0.6** → nếu A > 0.6: `Q_XTT = None`
- A = 0.0 nghĩa là van đóng → Q_XTT = 0 (hợp lý)

### V4 — Z_haluu (mực nước hạ lưu)
- Phải luôn < V1 (nước chảy từ thượng lưu xuống hạ lưu)
- Không qua bảng nội suy nên dải rộng hơn

### V5, V6 — Công suất tổ máy
- HPQ_2 chỉ có **3 điểm dữ liệu**: (P=0, Q=0), (P=6.75, Q=5.57), (P=9.4, Q=5.59)
- Ngoài 0–9.4 MW → extrapolation sai / None

---

## Kịch bản giả lập gợi ý

### Kịch bản 1 — Vận hành bình thường
```
V1 (Z_ho)   : 955–965 m      (dung tích ổn định, chưa tràn)
V2 (A_XTT)  : 0.1–0.3        (van mở một phần)
V3, V7 (Mưa): 0 mm           (không mưa)
V4 (Z_haluu): 936–940 m
V5 (P_H1)   : 6.0–8.0 MW
V6 (P_H2)   : 5.5–7.5 MW
```

### Kịch bản 2 — Mùa lũ (Z tăng dần)
```
V1 (Z_ho)   : bắt đầu 950 m → tăng dần lên 972 m (±0.2 m/chu kỳ)
V2 (A_XTT)  : mở dần từ 0.1 → 0.5 (xả lũ)
V3, V7 (Mưa): spike 5–20 mm mỗi vài chu kỳ
V4 (Z_haluu): tăng theo V1, luôn < V1
V5, V6      : 7.0–9.0 MW (phát đầy tải)
```

### Kịch bản 3 — Kiểm tra tràn
```
V1 (Z_ho)   : 970–973 m      (kích hoạt cả FFZQ + ZAQ + ZV)
V2 (A_XTT)  : 0.4–0.6        (van mở rộng)
V3, V7 (Mưa): 10–30 mm
V5, V6      : 8.0–9.4 MW
```

---

## Format MQTT payload phải gửi

Topic: `station/14ZL9BZG2H/data`

```json
{
  "tcp": {
    "ts": "2026-04-18T10:00:00+07:00",
    "V1": {"raw": 958.05, "real": 958.05},
    "V2": {"raw": 0.21,   "real": 0.21},
    "V3": {"raw": 0.0,    "real": 0.0},
    "V4": {"raw": 938.12, "real": 938.12},
    "V5": {"raw": 7.45,   "real": 7.45},
    "V6": {"raw": 7.02,   "real": 7.02},
    "V7": {"raw": 0.0,    "real": 0.0}
  }
}
```

> Vì `calc_mode=weight, weight=None` → firmware tính `real = raw × 1.0` → **raw và real bằng nhau**.

---

## Cấu hình thêm vào station_config.json (cho simulator Flask)

Thêm section `tcp` vào `sensors` của trạm `14ZL9BZG2H`:

```json
"tcp": [
  {"channel_code": "V1", "is_active": true, "unit": "m",  "calc_mode": "weight", "weight": 1.0, "raw_min": 942.0,  "raw_max": 973.25},
  {"channel_code": "V2", "is_active": true, "unit": "",   "calc_mode": "weight", "weight": 1.0, "raw_min": 0.0,    "raw_max": 0.6},
  {"channel_code": "V3", "is_active": true, "unit": "mm", "calc_mode": "weight", "weight": 1.0, "raw_min": 0.0,    "raw_max": 5.0},
  {"channel_code": "V4", "is_active": true, "unit": "m",  "calc_mode": "weight", "weight": 1.0, "raw_min": 932.0,  "raw_max": 945.0},
  {"channel_code": "V5", "is_active": true, "unit": "MW", "calc_mode": "weight", "weight": 1.0, "raw_min": 0.0,    "raw_max": 9.4},
  {"channel_code": "V6", "is_active": true, "unit": "MW", "calc_mode": "weight", "weight": 1.0, "raw_min": 0.0,    "raw_max": 9.4},
  {"channel_code": "V7", "is_active": true, "unit": "mm", "calc_mode": "weight", "weight": 1.0, "raw_min": 0.0,    "raw_max": 5.0}
]
```

> ⚠️ Simulator hiện tại dùng `random.randint(raw_min, raw_max)` → sẽ nhảy bừa.
> Cần nâng cấp `_build_payload()` lên **random walk** để giá trị liên tục hợp lý.
> Xem phần nâng cấp simulator bên dưới.

---

## Nâng cấp simulator: Random Walk

Thay thế `_build_payload` trong `simulator/mqtt_client.py`:

```python
# Trong __init__, thêm state khởi đầu:
self._sensor_state = {
    "V1": 958.0,   # Z_ho
    "V2": 0.2,     # A_XTT
    "V3": 0.0,     # Mưa_1
    "V4": 938.0,   # Z_haluu
    "V5": 7.5,     # P_H1
    "V6": 7.0,     # P_H2
    "V7": 0.0,     # Mưa_2
}

_WALK_PARAMS = {
    # code: (step_std, min, max)
    "V1": (0.05,  942.0, 973.25),
    "V2": (0.01,  0.0,   0.6),
    "V3": (0.0,   0.0,   50.0),   # xử lý riêng (spike)
    "V4": (0.02,  932.0, 945.0),
    "V5": (0.3,   0.0,   9.4),
    "V6": (0.3,   0.0,   9.4),
    "V7": (0.0,   0.0,   50.0),   # xử lý riêng (spike)
}

def _build_payload(self):
    import random
    payload = {}
    tcp_group = {"ts": _now_iso()}
    for code, (std, lo, hi) in _WALK_PARAMS.items():
        if code in ("V3", "V7"):
            # Mưa: 95% = 0, 5% spike 0–5mm
            val = random.uniform(0, 5) if random.random() < 0.05 else 0.0
        else:
            prev = self._sensor_state[code]
            val = prev + random.gauss(0, std)
            val = max(lo, min(hi, val))
            # V4 phải < V1
            if code == "V4":
                val = min(val, self._sensor_state["V1"] - 10)
        self._sensor_state[code] = round(val, 4)
        tcp_group[code] = {"raw": round(val, 4), "real": round(val, 4)}
    payload["tcp"] = tcp_group
    return payload
```
