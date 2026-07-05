# MQTT Mosquitto - Hệ thống Thủy điện

## Kiến trúc

```
                    ┌─────────────────────────┐
                    │   Mosquitto Broker       │
                    │   10.140.222.156:1883    │
                    │   Dynamic Security Plugin│
                    └────────┬────────────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
        ┌─────┴─────┐ ┌─────┴─────┐ ┌─────┴─────┐
        │  Device    │ │  Device    │ │  Django    │
        │  TD001     │ │  TD002     │ │  Backend   │
        │            │ │            │ │  (admin)   │
        └────────────┘ └────────────┘ └────────────┘
```

## Tài khoản

| Vai trò | Username | Password | Quyền |
|---------|----------|----------|-------|
| **Backend (Django)** | `admin` | `Admin@Mqtt2026` | Superuser - full access mọi topic + quản lý Dynamic Security |
| **Device** | `{device_id}` | Tạo khi add device | Chỉ pub/sub `station/{device_id}/#` |

## Topic Structure

```
station/
├── {device_id}/
│   ├── data        ← Device gửi dữ liệu sensor (Trạm → Server)
│   ├── config      ← Đồng bộ cấu hình sensor (2 chiều)
│   └── status      ← Trạng thái online/offline + ping/pong (2 chiều)
```

> Chi tiết payload xem [MQTT_PROTOCOL.md](MQTT_PROTOCOL.md)

## Phân quyền (ACL)

### Roles

| Role | Quyền | Topic Pattern |
|------|-------|---------------|
| `device_publish` | publishClientSend | `station/%u/data`, `station/%u/config`, `station/%u/status` |
| `device_subscribe` | subscribePattern + publishClientReceive | `station/%u/#` |
| `backend_full` | subscribe + publish + receive | `station/#` |

> `%u` = Mosquitto tự thay bằng username của client đang kết nối

### Groups

| Group | Roles | Mô tả |
|-------|-------|-------|
| `devices` | device_publish, device_subscribe | Mỗi device chỉ truy cập topic của chính nó |
| `backends` | backend_full | Full access tất cả station (không cần vì admin đã là superuser) |

## Cách ly Topic (Đã test)

| Hành động | Kết quả |
|-----------|---------|
| TD001 publish `station/TD001/data` | ✅ Thành công |
| TD001 publish `station/TD002/data` | ❌ Broker drop (không có quyền) |
| TD002 subscribe `station/TD001/#` | ❌ Không nhận được message |
| Backend subscribe `station/#` | ✅ Nhận được tất cả |

## Quản lý Device MQTT

Device được quản lý qua Mosquitto Dynamic Security Plugin. Code nằm trong `mqtt_service/device_manager.py`.

### API hàm Python (gọi trong Django)

```python
from mqtt_service.device_manager import (
    register_device,   # Tạo MQTT client mới trên broker
    delete_device,     # Xóa MQTT client khỏi broker
    disable_device,    # Khóa device (disconnect ngay, không cho kết nối lại)
    enable_device,     # Mở khóa device
)

# Tạo device — password tự sinh 16 ký tự nếu không truyền
register_device(device_id="TD001", password="MatKhau@123")

# Xóa / khóa / mở khóa
delete_device("TD001")
disable_device("TD001")
enable_device("TD001")
```

> Device được tự động tạo/xóa khi admin thêm/xóa Station trên giao diện Django Admin.

### MQTT Listener (management command)

```bash
python manage.py mqtt_listen    # Subscribe station/# — nhận data, config, status
```

## Django Backend sử dụng MQTT

Django kết nối broker với account `admin`:

```python
# settings.py
MQTT_BROKER = "10.140.222.156"
MQTT_PORT = 1883
MQTT_USER = "admin"
MQTT_PASS = "Admin@Mqtt2026"
```

### Các module MQTT

| Module | Chức năng |
|---|---|
| `mqtt_service/listener.py` | Subscribe `station/#`, xử lý data/config/status |
| `mqtt_service/config_publisher.py` | Build config từ DB + publish xuống trạm |
| `mqtt_service/device_manager.py` | Tạo/xóa/khóa MQTT client qua Dynamic Security Plugin |

### Listener xử lý

- **`station/{device_id}/data`** → parse payload → bulk create `SensorReading` → push WebSocket
- **`station/{device_id}/config`** → nếu `source: "device"` → cập nhật sensor config vào DB
- **`station/{device_id}/status`** → log (TODO: xử lý chi tiết)

### Config Publisher

```python
from mqtt_service.config_publisher import push_station_config

# Admin save config trên UI → đẩy xuống trạm
push_station_config(station)  # build payload từ DB + publish MQTT
```

## Luồng dữ liệu

```
Device (TD001)                    Broker                      Django Backend          Browser
    │                               │                              │                     │
    │── publish ──────────────────►│                              │                     │
    │   station/TD001/data         │── forward ─────────────────►│                     │
    │   {"analog":{"A1":{...}}}    │   station/TD001/data        │── WebSocket push ──►│
    │                               │                              │                     │
    │                               │◄── publish ─────────────────│                     │
    │◄── forward ──────────────────│   station/TD001/config      │  (Admin save UI)    │
    │   station/TD001/config       │   source: "server"          │                     │
    │                               │                              │                     │
    │── publish ──────────────────►│                              │                     │
    │   station/TD001/config       │── forward ─────────────────►│                     │
    │   source: "device"           │   station/TD001/config      │  (cập nhật DB)      │
```
