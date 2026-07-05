# MQTT Protocol Specification

> Quy ước giao tiếp MQTT giữa trạm IoT (phần cứng) và server Django.

---

## Tổng quan

| Topic | Hướng | QoS | Nội dung |
|---|---|---|---|
| `station/{device_id}/data` | Trạm → Server | 1 | ts + raw + real per sensor group |
| `station/{device_id}/config` | 2 chiều | 1 | source + mode (debug) + calc_mode/weight/x1/y1/x2/y2 |
| `station/{device_id}/status` | 2 chiều | 1 | online/offline + ping/pong |
| `station/{device_id}/cmd` | Server → Trạm | 1 | Lệnh điều khiển (VD: reset kênh DI) |
| `station/{device_id}/ack` | Trạm → Server | 1 | Xác nhận đã thực hiện lệnh |

- `{device_id}` = mã trạm 10 ký tự (VD: `O1SGXJNPFJ`)
- Trạm xác thực MQTT bằng `device_id` (username) + `mqtt_password` (password)

---

## Topic 1: `station/{device_id}/data`

**Hướng:** Trạm → Server

**Mục đích:** Gửi dữ liệu đo từ tất cả sensor

### Payload mẫu

```json
{
  "analog": {
    "ts": "2026-03-31T12:00:00+07:00",
    "A1": { "raw": 1023, "real": 12.5 },
    "A2": { "raw": 512, "real": 6.24 },
    "A3": null
  },
  "encoder": {
    "ts": "2026-03-31T12:00:00+07:00",
    "E1": { "raw": 855, "real": 85.5 },
    "E2": null
  },
  "di": {
    "ts": "2026-03-31T12:00:00+07:00",
    "DI1": { "raw": 123, "real": 12.3 }
  },
  "rs485_1": {
    "ts": "2026-03-31T12:00:01+07:00",
    "1:0": { "raw": 4567, "real": 2.45 },
    "1:2": { "raw": 1234, "real": 1.87 }
  },
  "rs485_2": {
    "ts": "2026-03-31T12:00:01+07:00",
    "2:10": { "raw": 999, "real": 99.9 }
  },
  "tcp": {
    "ts": "2026-03-31T12:00:02+07:00",
    "1:1": { "raw": 5500, "real": 3.12 },
    "1:4": { "raw": 2980, "real": 2.98 }
  },
  "iec62056": {
    "ts": "2026-03-31T12:00:03+07:00",
    "1.0.1.8.0": { "raw": 123456, "real": 1234.56 }
  }
}
```

### Quy tắc

- Chỉ gửi group nào **có dữ liệu** — không bắt buộc gửi hết
- Mỗi group có **`ts` riêng** (bắt buộc) — ISO 8601 format
- Mỗi sensor: `{ "raw": <số>, "real": <số> }`
- `null` = sensor lỗi / không đọc được

### Channel code

| Group | Channel code | Ví dụ |
|---|---|---|
| `analog` | `A1` → `A8` | `"A1": { "raw": 1023, "real": 12.5 }` |
| `encoder` | `E1`, `E2` | `"E1": { "raw": 855, "real": 85.5 }` |
| `di` | `DI1` | `"DI1": { "raw": 123, "real": 12.3 }` |
| `rs485_1` | `{slave_id}:{register}` | `"1:0": { "raw": 4567, "real": 2.45 }` |
| `rs485_2` | `{slave_id}:{register}` | `"2:10": { "raw": 999, "real": 99.9 }` |
| `tcp` | `{slave_id}:{register}` | `"1:1": { "raw": 5500, "real": 3.12 }` |
| `iec62056` | `{obis_code}` | `"1.0.1.8.0": { "raw": 123456, "real": 1234.56 }` |

---

## Topic 2: `station/{device_id}/config`

**Hướng:** 2 chiều

**Mục đích:** Đồng bộ cấu hình tính toán + chế độ debug giữa server và phần cứng

- **Server → Trạm** (`source: "server"`): Admin sửa config trên UI → đẩy xuống phần cứng
- **Trạm → Server** (`source: "device"`): Phần cứng báo config hiện tại → server cập nhật DB

### Payload mẫu — Server → Trạm

```json
{
  "source": "server",
  "mode": {
    "debug": true
  },
  "analog": {
    "A1": {
      "calc_mode": "weight",
      "weight": 0.012207,
      "x1": null,
      "y1": null,
      "x2": null,
      "y2": null
    },
    "A2": {
      "calc_mode": "interpolation_2point",
      "weight": null,
      "x1": 0,
      "y1": 0,
      "x2": 4095,
      "y2": 100
    }
  },
  "rs485_1": {
    "1:0": {
      "calc_mode": "weight",
      "weight": 1.0,
      "x1": null,
      "y1": null,
      "x2": null,
      "y2": null
    }
  }
}
```

### Payload mẫu — Trạm → Server

```json
{
  "source": "device",
  "analog": {
    "A1": {
      "calc_mode": "weight",
      "weight": 0.015,
      "x1": null,
      "y1": null,
      "x2": null,
      "y2": null
    }
  }
}
```

### Quy tắc

- **`source`** (bắt buộc): `"server"` hoặc `"device"` — xác định ai gửi
- Chỉ gửi field nào **thay đổi** — không bắt buộc gửi hết
- Bên nhận field nào thì cập nhật field đó, giữ nguyên phần còn lại
- Server **bỏ qua** message có `source: "server"` (tránh loop)
- Phần cứng **bỏ qua** message có `source: "device"` (tránh loop)

### Khi nào phần cứng gửi config lên?

1. **Boot / reconnect** — gửi full config đang dùng (`source: "device"`)
2. **Sau khi nhận config từ server** — echo lại để xác nhận đã áp dụng
3. **Khi kỹ thuật viên calibrate tại hiện trường** — nếu có giao diện local

### Mode

| Field | Giá trị | Ý nghĩa |
|---|---|---|
| `debug: true` | Bật | Gửi data **liên tục** (realtime, mỗi lần đọc xong là gửi) |
| `debug: false` | Tắt | Gửi data **theo chu kỳ cố định** (phần cứng tự quyết) |

### Sensor config

| Field | Kiểu | Mô tả |
|---|---|---|
| `calc_mode` | `"weight"` \| `"interpolation_2point"` | Phương pháp tính real từ raw |
| `weight` | `number` \| `null` | Hệ số nhân: `real = raw × weight` |
| `x1` | `number` \| `null` | Điểm nội suy 1 — giá trị raw |
| `y1` | `number` \| `null` | Điểm nội suy 1 — giá trị real |
| `x2` | `number` \| `null` | Điểm nội suy 2 — giá trị raw |
| `y2` | `number` \| `null` | Điểm nội suy 2 — giá trị real |

---

## Topic 3: `station/{device_id}/status`

**Hướng:** 2 chiều

**Mục đích:** Báo trạng thái kết nối

### Trạm → Server (báo online)

```json
{
  "status": "online",
  "ts": "2026-03-31T12:00:00+07:00"
}
```

### Server → Trạm (ping)

```json
{
  "ping": true
}
```

### Trạm → Server (pong)

```json
{
  "pong": true,
  "ts": "2026-03-31T12:00:00+07:00"
}
```

---

## Ví dụ thực tế

### Trạm NXL3_1 (chỉ có Analog A1, Encoder E1, DI1)

**MQTT Auth:** `O1SGXJNPFJ` / `ICgElTolm6FK!qRr`

**Publish `station/O1SGXJNPFJ/data`:**

```json
{
  "analog": {
    "ts": "2026-03-31T12:00:00+07:00",
    "A1": { "raw": 1023, "real": 12.5 }
  },
  "encoder": {
    "ts": "2026-03-31T12:00:00+07:00",
    "E1": { "raw": 855, "real": 85.5 }
  },
  "di": {
    "ts": "2026-03-31T12:00:00+07:00",
    "DI1": { "raw": 123, "real": 12.3 }
  }
}
```

### Trạm NXL3_2 (Analog A1 + RS485 Bus1 + Modbus TCP)

**MQTT Auth:** `G104NN16TT` / `lx9$Hu1PrjJDlF3c`

**Publish `station/G104NN16TT/data`:**

```json
{
  "analog": {
    "ts": "2026-03-31T12:00:00+07:00",
    "A1": { "raw": 850, "real": 10.38 }
  },
  "rs485_1": {
    "ts": "2026-03-31T12:00:01+07:00",
    "1:0": { "raw": 2450, "real": 2.45 },
    "1:2": { "raw": 1870, "real": 1.87 }
  },
  "tcp": {
    "ts": "2026-03-31T12:00:02+07:00",
    "1:1": { "raw": 3120, "real": 3.12 },
    "1:4": { "raw": 2980, "real": 2.98 }
  }
}
```

---

---

## Triển khai server (Django)

### `mqtt_service/listener.py` — Subscribe & xử lý dữ liệu đến

| Hàm | Mô tả |
|-----|-------|
| `start_listener()` | Khởi động MQTT client, subscribe `station/#`, loop mãi |
| `on_connect(...)` | Callback kết nối broker — subscribe `station/#` QoS 1 |
| `on_message(...)` | Route message theo topic suffix → `_handle_data` / `_handle_config` |
| `on_disconnect(...)` | Log khi mất kết nối |
| `_parse_topic(topic)` | Parse `station/{device_id}/{suffix}` → `(suffix, device_id)` |
| `_handle_data(device_id, payload)` | Lưu `SensorReading` (bulk_create) + push WebSocket + cập nhật `last_seen_at` |
| `_handle_config(device_id, payload)` | Nhận config từ phần cứng (`source=device`) → cập nhật calc fields vào DB |
| `_find_sensor(station, group, code)` | Tra cứu sensor config record theo group + channel_code |
| `_parse_timestamp(ts_str)` | Parse ISO 8601 → datetime, fallback server time nếu lỗi |
| `_to_decimal(value)` | Convert raw/real → `Decimal`, trả `None` nếu lỗi |

**Xử lý `delay_seconds`:** tính `(server_now - ts)`, đánh dấu `is_late=True` nếu delay > 300s.

---

### `mqtt_service/config_publisher.py` — Publish config xuống trạm

| Hàm | Mô tả |
|-----|-------|
| `build_station_config(station)` | Đọc tất cả sensor config từ DB → build dict payload theo spec (chỉ sensor `is_active=True`) |
| `publish_config(device_id, payload)` | Tạo MQTT client tạm → publish `station/{device_id}/config` QoS 1 → disconnect |
| `push_station_config(station)` | Tiện ích: `build` + `publish` trong background thread, không block HTTP response |

**Gọi khi nào:** Admin save config trên UI → `push_station_config(station)` tự động được gọi.

---

### `mqtt_service/device_manager.py` — Quản lý client trên broker (Mosquitto Dynamic Security)

| Hàm | Mô tả |
|-----|-------|
| `register_device(device_id, password)` | Tạo MQTT client mới trên broker với group `devices` |
| `delete_device(device_id)` | Xóa MQTT client khỏi broker |
| `disable_device(device_id)` | Khóa client (ngắt kết nối ngay, từ chối reconnect) |
| `enable_device(device_id)` | Mở khóa client |
| `ensure_admin_acl()` | Đảm bảo role `super-admin` có quyền pub/sub `station/#` |
| `ensure_devices_group_acl()` | Đảm bảo group `devices` có ACL đúng cho các topic station |
| `ensure_all_acl()` | Gọi cả `ensure_admin_acl` + `ensure_devices_group_acl` |
| `_send_command(commands)` | Gửi lệnh tới `$CONTROL/dynamic-security/v1`, trả dict response |
| `_generate_device_password(length)` | Tạo password ngẫu nhiên `letters+digits+!@#$%` |

---

### `mqtt_service/management/commands/mqtt_listen.py` — Management command

```bash
python manage.py mqtt_listen
```

Chạy `ensure_all_acl()` rồi gọi `start_listener()`. Dùng để khởi động service cùng server.

---

## Danh sách trạm hiện tại

| Trạm | device_id | MQTT User | MQTT Pass |
|---|---|---|---|
| NXL3_1 | `O1SGXJNPFJ` | `O1SGXJNPFJ` | `ICgElTolm6FK!qRr` |
| NXL3_2 | `G104NN16TT` | `G104NN16TT` | `lx9$Hu1PrjJDlF3c` |
| NXL3_3 | `LYD2BJXXFI` | `LYD2BJXXFI` | `$I5bsXU3oM3kpDSK` |
| NXL3_4 | `K82PW675IG` | `K82PW675IG` | `Udc2WuqKpPfLtvbn` |
| NXL3_5 | `ROO1KD2FOJ` | `ROO1KD2FOJ` | `WutoNLg6MwepRO%f` |

---

## Topic 4: `station/{device_id}/cmd`

**Hướng:** Server → Trạm  
**QoS:** 1  
**Mục đích:** Server gửi lệnh điều khiển xuống trạm (VD: reset kênh đếm mưa lúc 0h)

### Payload

```json
{
  "cmd": "reset_di",
  "cmd_id": "550e8400-e29b-41d4-a716-446655440000",
  "channel": "DI1"
}
```

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `cmd` | string | ✓ | Mã lệnh cần thực hiện (xem bảng lệnh bên dưới) |
| `cmd_id` | string (UUID v4) | ✓ | ID duy nhất của lệnh — dùng để gửi lại trong `ack` |
| `channel` | string | Tùy lệnh | Kênh cụ thể cần tác động |

### Bảng lệnh hiện tại

| `cmd` | `channel` | Hành động |
|---|---|---|
| `reset_di` | `DI1` | Reset bộ đếm xung kênh DI1 về 0 (reset lượng mưa ngày) |

### Yêu cầu phần cứng

1. **Subscribe** topic `station/{device_id}/cmd` sau khi kết nối MQTT thành công.
2. Khi nhận được message:
   - Parse JSON, đọc trường `cmd`.
   - Thực hiện hành động tương ứng (VD: `reset_di` → ghi DI1 = 0).
   - Gửi lại ack về topic `station/{device_id}/ack` với đúng `cmd_id` đã nhận.
3. Nếu không gửi ack trong **60 giây**, server sẽ gửi lại lệnh. Server retry tối đa **5 lần**.

---

## Topic 5: `station/{device_id}/ack`

**Hướng:** Trạm → Server  
**QoS:** 1  
**Mục đích:** Trạm xác nhận đã thực hiện xong lệnh từ server

### Payload

```json
{
  "ack": "550e8400-e29b-41d4-a716-446655440000",
  "status": "ok"
}
```

| Trường | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|
| `ack` | string (UUID v4) | ✓ | Sao chép nguyên `cmd_id` nhận từ lệnh |
| `status` | string | ✓ | Kết quả thực hiện: `"ok"` (hiện tại chỉ chấp nhận `"ok"`) |

### Luồng hoàn chỉnh (cmd → ack)

```
Server                              Trạm (Firmware)
  │                                     │
  │── CMD  topic: .../cmd ──────────────►│
  │   {cmd, cmd_id, channel}             │
  │                                      │  (thực hiện lệnh)
  │◄─ ACK  topic: .../ack ──────────────│
  │   {ack: <cmd_id>, status: "ok"}      │
  │                                     │
  │  [nếu không nhận ack trong 60s]      │
  │── CMD retry (tối đa 5 lần) ─────────►│
```

### Lưu ý quan trọng

- Trường `ack` trong payload phải là **chính xác** giá trị `cmd_id` nhận được — server dùng UUID này để tra cứu.
- Nếu sau 5 lần retry vẫn không có ack, server sẽ tạo cảnh báo (notification) và **không gửi thêm**.
- Trạm chỉ cần **Publish** topic `.../ack`. Server không publish lên topic này.
