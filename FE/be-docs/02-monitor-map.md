# 02 — Monitor Map (`/monitor/map/`)

Màn hình bản đồ Goong hiển thị vị trí + trạng thái realtime của các trạm đo.

---

## Dữ liệu cần

| Thứ | Nguồn | Endpoint |
|-----|-------|----------|
| Goong Maptiles key | Django settings | `GET /api/v1/app-info/` (thêm field) |
| Danh sách trạm + trạng thái | DB + last_seen_at | `GET /api/v1/stations/map/` |

---

## 1. Lấy Goong key — endpoint riêng yêu cầu login

```
GET /api/v1/config/
```

> ⚠️ Yêu cầu đăng nhập — key **không** nằm trong `app-info` (public).

### Response — 200 OK

```json
{
  "goong_maptiles_key": "F36U8fZsPfW2yr97XHISwvib2TdJIyq4LLaGwYQ4"
}
```

### Response — 401 (chưa login)

```json
{
  "detail": "Authentication credentials were not provided."
}
```

---

## 2. Danh sách trạm cho bản đồ

```
GET /api/v1/stations/map/
```

> Yêu cầu đăng nhập (cookie `access_token`).

### Response — 200 OK

```json
[
  {
    "id": 1,
    "name": "Trạm Thủy điện NXL3",
    "device_id": "14ZL9BZG2H",
    "plant_code": "NXL3",
    "province": "Lào Cai",
    "lat": 22.123456,
    "lng": 103.654321,
    "status": "online",
    "last_seen_at": "2026-07-05T04:30:00+07:00"
  }
]
```

### Quy tắc tính `status`

| Điều kiện | `status` |
|-----------|----------|
| `station_status == "maintenance"` | `"warning"` |
| `last_seen_at` trong vòng **10 phút** gần nhất | `"online"` |
| Còn lại | `"offline"` |

### Response — 401 Unauthorized

```json
{
  "detail": "Authentication credentials were not provided."
}
```

---

## Màu marker trên bản đồ

| `status` | Màu |
|----------|-----|
| `online` | 🟢 Xanh lá |
| `offline` | 🔴 Đỏ |
| `warning` | 🟡 Vàng |

---

## Trạng thái backend

| Endpoint | Trạng thái |
|----------|------------|
| `GET /api/v1/config/` (goong key — yêu cầu login) | ✅ Hoàn thành |
| `GET /api/v1/stations/map/` | ✅ Hoàn thành |
