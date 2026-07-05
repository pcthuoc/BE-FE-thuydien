# DEBUG: Dự báo thời tiết theo lưu vực không hiện

**Trang:** `/monitor/map/` — Click vào vùng lưu vực nhưng panel dự báo thời tiết không mở.

---

## Sơ đồ luồng hoạt động

```
Click vùng lưu vực (polygon trên map)
    │
    ▼
JS: openWeatherPanel(zoneId, zoneName)
    │
    ▼
fetch GET /api/watershed/{id}/weather/
    │
    ▼
WeatherForecastApiView.get()
    │
    ├─ WatershedZone.objects.get(pk=pk)
    │
    ▼
fetch_and_store(zone, force=False)
    │
    ├─ Nếu có cache hôm nay → _merge_from_cache() → trả dict
    │
    └─ Nếu chưa có → gọi Meteoblue API
           │
           └─ https://my.meteoblue.com/packages/basic-1h_basic-day_multimodel-1h
               ?apikey=...&lat=...&lon=...&format=json&forecast_days=4
    │
    ▼
Trả JsonResponse → JS render bảng màu mưa
```

---

## Bước 1 — Kiểm tra Browser (DevTools)

Mở **F12 → tab Network**, reload trang, click vào vùng lưu vực.

### 1a. Request `/api/watershed/` (load danh sách lưu vực)

| Kết quả | Nguyên nhân | Fix |
|---|---|---|
| `302` redirect về `/accounts/login/` | Session hết hạn / cookie không gửi | Đăng nhập lại, kiểm tra `SESSION_COOKIE_DOMAIN` |
| `200` nhưng `zones: []` | DB không có lưu vực nào | Tạo lại lưu vực hoặc restore DB |
| `404` | URL chưa đăng ký | Kiểm tra `urls.py` |

> **Nếu `zones: []`** → không có polygon trên map → không có click handler → **panel không bao giờ mở**.

### 1b. Request `/api/watershed/{id}/weather/` (khi click lưu vực)

| HTTP Status | Nguyên nhân | Fix |
|---|---|---|
| **302** → login | `LoginRequiredMixin` chặn | Session/cookie bị mất sau deploy |
| **503** `{"error": "Không thể lấy dữ liệu dự báo"}` | Meteoblue API lỗi + không có cache | Check API key, network từ container |
| **500** Internal Server Error | Exception backend | Xem Django log |
| **200** `{"error": "Not found"}` | Zone ID không tồn tại trong DB | Restore DB hoặc tạo lại zone |
| **Không có request nào** | JS không trigger → click không vào polygon | Check bước 2 |

---

## Bước 2 — Kiểm tra JS có load đúng zones không

Trong Console tab (DevTools) paste:

```js
// Kiểm tra /api/watershed/ trả gì
fetch('/api/watershed/').then(r => r.json()).then(d => console.log(d))
```

- Nếu redirect về HTML login page → xem **Bước 4 (session)**
- Nếu `zones` rỗng → xem **Bước 3 (DB)**
- Nếu có zones nhưng vẫn không click được → kiểm tra `forecast_lat/forecast_lon` có null không (dùng centroid thì vẫn OK)

---

## Bước 3 — Kiểm tra Database

```bash
python manage.py showmigrations station | grep -E "weather|watershed"
```

Phải có:
```
[X] 00XX_watershedzone
[X] 00XX_weatherforecast_watershed_forecast_coords
```

Nếu chưa migrate:
```bash
python manage.py migrate
```

Kiểm tra bảng có dữ liệu:
```bash
python manage.py shell -c "
from station.models import WatershedZone, WeatherForecast
print('Zones:', WatershedZone.objects.count())
print('Forecasts:', WeatherForecast.objects.count())
"
```

---

## Bước 4 — Kiểm tra Meteoblue API Key

```bash
python manage.py shell
```

```python
from django.conf import settings
print('API Key:', settings.METEOBLUE_API_KEY)  # Không được là default demo key

# Test gọi thẳng API:
import requests
r = requests.get(
    "https://my.meteoblue.com/packages/basic-1h_basic-day_multimodel-1h",
    params={
        "apikey": settings.METEOBLUE_API_KEY,
        "lat": 16.5, "lon": 106.0,
        "format": "json", "forecast_days": 1
    },
    timeout=15
)
print(r.status_code)
print(r.text[:500])
```

**Response kỳ vọng:** `200` + JSON có key `multimodel` và `metadata.models`

**Nếu lỗi:**
- `401` / `403` → API key sai hoặc hết quota
- `ConnectionError` / timeout → Container không reach được `my.meteoblue.com`

---

## Bước 5 — Kiểm tra khi deploy Docker

### 5a. Biến môi trường

Trong `site.env` (hoặc `docker-compose.yml environment:`):

```env
METEOBLUE_API_KEY=<key_thật>
```

> File [`iot_monitor/settings.py`](iot_monitor/settings.py) dòng 170 có default `'iVrpAt5b73joQGuW'` — key này có thể là key test/demo, cần thay bằng key sản xuất.

### 5b. Migration trong container

```bash
docker exec <container_name> python manage.py migrate
docker exec <container_name> python manage.py showmigrations station
```

### 5c. DB SQLite không persist

Nếu dùng SQLite, kiểm tra volume mount trong `docker-compose.yml`:

```yaml
volumes:
  - ./db.sqlite3:/app/db.sqlite3  # phải có dòng này
```

Nếu thiếu → mỗi lần restart container DB sẽ reset → mất hết WatershedZone.

### 5d. CSRF / Session cookie domain

Nếu domain production khác localhost, cần thêm vào `settings.py`:

```python
CSRF_TRUSTED_ORIGINS = ['https://yourdomain.com']
SESSION_COOKIE_DOMAIN = 'yourdomain.com'  # nếu cần
```

### 5e. Network ra ngoài từ container

```bash
docker exec <container_name> curl -I https://my.meteoblue.com
# Kỳ vọng: HTTP/2 200 hoặc 301/302
# Nếu timeout/refused → firewall server chặn outbound HTTPS
```

---

## Bước 6 — Xem Django log

```bash
# Xem log real-time trong container
docker logs -f <container_name> 2>&1 | grep -E "Weather|Meteoblue|watershed|ERROR|Exception"

# Hoặc nếu có file log
tail -f /path/to/django.log | grep -E "Weather|Meteoblue|ERROR"
```

---

## Tóm tắt thứ tự debug nhanh nhất

```
DevTools Network → click lưu vực → /api/watershed/{id}/weather/ trả gì?
│
├─ Không có request    → /api/watershed/ trả zones:[] → DB trống → migrate + tạo lại zone
├─ 302 redirect        → Session/cookie mất → đăng nhập lại, check CSRF_TRUSTED_ORIGINS
├─ 503                 → Meteoblue API fail → check METEOBLUE_API_KEY + outbound network
├─ 500                 → xem Django log container
└─ 200 nhưng panel vẫn không hiện → xem Console JS error
```

---

## File liên quan

| File | Vai trò |
|---|---|
| [resources/assets/js/stations-map.js](resources/assets/js/stations-map.js) | JS frontend: render map, click handler, gọi API |
| [station/views/weather.py](station/views/weather.py) | API view `GET /api/watershed/<pk>/weather/` |
| [station/services/__init__.py](station/services/__init__.py) | `fetch_and_store()` — gọi Meteoblue, cache DB |
| [station/models/watershed.py](station/models/watershed.py) | Model `WatershedZone` |
| [station/models/weather.py](station/models/weather.py) | Model `WeatherForecast` (cache) |
| [iot_monitor/urls.py](iot_monitor/urls.py) | URL routing cho `/api/watershed/` |
| [iot_monitor/settings.py](iot_monitor/settings.py) | `METEOBLUE_API_KEY` (dòng 170) |
| [environment/site.env.example](environment/site.env.example) | Mẫu biến môi trường |
