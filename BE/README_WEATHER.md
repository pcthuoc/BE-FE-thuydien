# Tính năng Dự báo Mưa theo Lưu vực

> **Trạng thái**: Đang lên kế hoạch — chưa implement  
> **API**: Meteoblue Multimodel Packages  
> **Phạm vi**: Dự báo lượng mưa theo từng lưu vực (WatershedZone), không theo trạm đơn lẻ

---

## 1. Tổng quan tính năng

Người dùng có thể click vào polygon lưu vực trên bản đồ để xem bảng dự báo mưa theo giờ, theo từng mô hình khí tượng, trong 4 ngày (hôm nay + 3 ngày tới).

**Luồng chính:**
```
Click polygon lưu vực
    → Kiểm tra cache DB (WeatherForecast)
    → Nếu chưa có hoặc quá cũ → gọi Meteoblue API → lưu DB
    → Hiển thị bảng mưa per-model × per-hour trong panel bên phải màn hình
```

---

## 2. Meteoblue Multimodel API

### Endpoint

```
GET https://my.meteoblue.com/packages/basic-1h_basic-day
    ?apikey=iVrpAt5b73joQGuW
    &lat={forecast_lat}
    &lon={forecast_lon}
    &format=json
    &forecast_days=4
```

> **Lưu ý**: Đây là **Multimodel Packages** (`/packages/`), không phải single-model endpoint.

### Cấu trúc response (`demo.json`)

```json
{
  "metadata": {
    "models": ["NEMSGLOBAL", "NEMSGLOBAL_E", "AS01", "IFS025", "ICON",
                "GFS05", "MFGLOBAL", "UMGLOBAL10", "GEM15", "AIFS025", "IFSHRES"],
    "latitude": 21.02,
    "longitude": 105.83,
    "utc_timeoffset": 7.0
  },
  "units": {
    "precipitation": "mm",
    "temperature": "C",
    "windspeed": "km/h",
    "time": "YYYY-MM-DD HH:MM"
  },
  "data_1h": {
    "time": ["2026-04-05 00:00", "2026-04-05 01:00", ...],   // 97 giờ
    "precipitation": [0.0, 0.0, 0.15, ...],                  // tổng hợp consensus
    "precipitation_probability": [10, 0, 35, ...],
    "temperature": [...],
    "windspeed": [...],
    ...
  },
  "data_day": {
    "time": ["2026-04-05", "2026-04-06", "2026-04-07", "2026-04-08"],
    "precipitation": [...],
    "temperature_max": [...],
    "temperature_min": [...],
    ...
  },
  "multimodel": {
    "data_1h": {
      "time": ["2026-04-05 00:00", ...],            // list[97]
      "precipitation": [                             // list[11] model x list[97] giờ
        [0.0, 0.0, ...],   // NEMSGLOBAL  (index 0)
        [0.0, 0.0, ...],   // NEMSGLOBAL_E (index 1)
        [0.0, 0.0, ...],   // AS01          (index 2)
        [0.0, 0.0, ...],   // IFS025        (index 3)
        [0.0, 0.0, ...],   // ICON          (index 4)
        [0.0, 0.0, ...],   // GFS05         (index 5)
        [0.0, 0.0, ...],   // MFGLOBAL      (index 6)
        [0.0, 0.0, ...],   // UMGLOBAL10    (index 7)
        [0.0, 0.0, ...],   // GEM15         (index 8)
        [0.0, 0.0, ...],   // AIFS025       (index 9)
        [0.0, 0.0, ...]    // IFSHRES       (index 10)
      ],
      "temperature": [...],   // list[11] — tương tự
      "windspeed":   [...],   // list[11]
      "cloudcover":  [...],   // list[11]
      "relativehumidity": [...], // list[11]
      "winddirection":   [...],  // list[11]
      "shortwaveradiation": [...], // list[11]
      "temperature_spread": [...], // list[97] — spread giữa các model
      "windspeed_spread": [...]    // list[97]
    }
  }
}
```

### Giải mã 97 giờ

`forecast_days=4` → API trả về từ giờ hiện tại đến hết ngày thứ 4. Thực tế 97 điểm = 4 ngày × 24 giờ + 1 giờ đệm cho timezone.

Ví dụ fetch lúc 07:00 ngày 5/4 → `time[0] = "2026-04-05 00:00"` (midnight UTC+7).

### Mapping model → tên hiển thị (đề xuất)

| API Name       | Tên hiển thị | Ghi chú                    |
|----------------|--------------|----------------------------|
| `NEMSGLOBAL`   | NEMS Global  | Meteoblue's global NWP     |
| `NEMSGLOBAL_E` | NEMS-E       | Ensemble variant           |
| `AS01`         | AS01         | Asia 1km model             |
| `IFS025`       | ECMWF IFS    | IFS 0.25° (ECMWF)          |
| `ICON`         | ICON         | DWD Germany                |
| `GFS05`        | GFS          | NOAA GFS 0.5°              |
| `MFGLOBAL`     | ARPEGE       | Météo-France global        |
| `UMGLOBAL10`   | UM Global    | UK Met Office              |
| `GEM15`        | GEM          | Environment Canada         |
| `AIFS025`      | AIFS         | ECMWF AI Forecast System   |
| `IFSHRES`      | IFS HRES     | ECMWF High-Resolution      |

---

## 3. Thay đổi Database

### 3.1) WatershedZone — thêm 2 fields

```python
# station/models/watershed.py
forecast_lat = models.DecimalField(
    max_digits=9, decimal_places=6,
    null=True, blank=True,
    verbose_name="Latitude dự báo"
)
forecast_lon = models.DecimalField(
    max_digits=9, decimal_places=6,
    null=True, blank=True,
    verbose_name="Longitude dự báo"
)
```

Nếu `forecast_lat/lon` chưa được chấm → fallback: tính centroid polygon từ `coordinates`.

### 3.2) WeatherForecast — model mới

```python
# station/models/weather.py
class WeatherForecast(models.Model):
    zone        = models.ForeignKey(WatershedZone, on_delete=models.CASCADE, related_name='forecasts')
    forecast_date = models.DateField(verbose_name="Ngày dự báo")  # ngày của dòng này (YYYY-MM-DD)
    fetched_at  = models.DateTimeField(auto_now=True)
    hourly_data = models.JSONField(
        help_text="Raw multimodel.data_1h từ API cho 4 ngày bắt đầu từ forecast_date"
    )

    class Meta:
        unique_together = ('zone', 'forecast_date')
        ordering = ['forecast_date']
```

**Giải thích `hourly_data`**: Lưu toàn bộ `multimodel.data_1h` + `metadata.models` của lần fetch mới nhất cho lưu vực đó.

---

## 4. Logic ghi đè / cập nhật

Mỗi lần gọi API trả về dữ liệu cho 4 ngày liên tiếp (hôm nay, +1, +2, +3).  
Logic `upsert`:

```
Ngày fetch = T:
  - Lưu/ghi đè dòng (zone, T)   với API response gốc
  - Lưu/ghi đè dòng (zone, T+1) với slice giờ 24..47
  - Lưu/ghi đè dòng (zone, T+2) với slice giờ 48..71
  - Lưu/ghi đè dòng (zone, T+3) với slice giờ 72..96
```

Ưu điểm: Dự báo ngày T+1 được cập nhật mỗi ngày → chính xác hơn.  
Khi query ngày cụ thể: lấy bản ghi có `forecast_date = ngày` và `fetched_at` mới nhất.

---

## 5. Kiến trúc backend

```
station/
├── models/
│   ├── watershed.py       ← thêm forecast_lat, forecast_lon
│   └── weather.py         ← WeatherForecast (mới)
├── services/
│   └── weather_service.py ← fetch API + upsert DB (mới)
├── views/
│   └── weather.py         ← API endpoint JSON (mới)
└── management/
    └── commands/
        └── fetch_weather.py ← cron command (mới)
```

### 5.1) `station/services/weather_service.py`

```python
import requests
from datetime import date, timedelta
from django.conf import settings
from station.models import WatershedZone, WeatherForecast

METEOBLUE_URL = "https://my.meteoblue.com/packages/basic-1h_basic-day"

def get_centroid(coordinates):
    """Tính centroid gần đúng từ polygon GeoJSON [[lng, lat], ...]"""
    lngs = [p[0] for p in coordinates[0]]
    lats = [p[1] for p in coordinates[0]]
    return sum(lats) / len(lats), sum(lngs) / len(lngs)

def fetch_and_store(zone: WatershedZone, force=False) -> dict | None:
    """
    Fetch Meteoblue multimodel cho zone này.
    Trả về dict data_1h (đã xử lý) hoặc None nếu lỗi.
    Nếu force=False và đã có bản ghi hôm nay → skip fetch, trả về cache.
    """
    today = date.today()
    existing = WeatherForecast.objects.filter(zone=zone, forecast_date=today).first()
    if existing and not force:
        return existing.hourly_data

    lat = zone.forecast_lat or None
    lon = zone.forecast_lon or None
    if lat is None or lon is None:
        lat, lon = get_centroid(zone.coordinates)

    params = {
        "apikey": settings.METEOBLUE_API_KEY,
        "lat": float(lat),
        "lon": float(lon),
        "format": "json",
        "forecast_days": 4,
    }

    try:
        resp = requests.get(METEOBLUE_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        # Log lỗi, trả về cache cũ nếu có
        # logger.error(...)
        return existing.hourly_data if existing else None

    models_list = data["metadata"]["models"]
    mm_1h = data["multimodel"]["data_1h"]
    time_axis = mm_1h["time"]  # list[97]

    # Upsert theo từng ngày
    HOURS_PER_DAY = 24
    for day_offset in range(4):
        forecast_date = today + timedelta(days=day_offset)
        start = day_offset * HOURS_PER_DAY
        end = start + HOURS_PER_DAY  # slice [start:end]
        if day_offset == 0:
            start = 0  # ngày đầu lấy từ giờ 0

        day_data = {
            "models": models_list,
            "time": time_axis[start:end],
            "precipitation": [m[start:end] for m in mm_1h["precipitation"]],
            "temperature": [m[start:end] for m in mm_1h["temperature"]],
            "windspeed": [m[start:end] for m in mm_1h["windspeed"]],
            "cloudcover": [m[start:end] for m in mm_1h["cloudcover"]],
        }

        WeatherForecast.objects.update_or_create(
            zone=zone,
            forecast_date=forecast_date,
            defaults={"hourly_data": day_data},
        )

    # Trả về data ngày hôm nay (full 4 ngày để render)
    full_data = {
        "models": models_list,
        "time": time_axis,
        "precipitation": mm_1h["precipitation"],
    }
    return full_data
```

### 5.2) `station/views/weather.py` — API endpoint

```python
# GET /api/watershed/<zone_id>/weather/
# Response: { zone_id, zone_name, models: [...], time: [...], precipitation: [[...], ...] }

# Lazy trigger: gọi fetch_and_store nếu cần
```

### 5.3) `station/management/commands/fetch_weather.py` — Cron command

```python
from django.core.management.base import BaseCommand
from station.models import WatershedZone
from station.services.weather_service import fetch_and_store

class Command(BaseCommand):
    help = "Fetch Meteoblue weather forecast for all watershed zones"

    def handle(self, *args, **options):
        zones = WatershedZone.objects.filter(
            forecast_lat__isnull=False,
            forecast_lon__isnull=False
        )
        if not zones.exists():
            # Fallback: fetch tất cả zone dùng centroid
            zones = WatershedZone.objects.all()

        for zone in zones:
            result = fetch_and_store(zone, force=True)
            status = "OK" if result else "FAIL"
            self.stdout.write(f"  [{status}] {zone.name}")
```

**Cron cấu hình** (crontab hoặc celery beat):
```cron
5 0 * * * /path/to/venv/bin/python /path/to/manage.py fetch_weather
```
→ Chạy lúc 00:05 hàng ngày (sau nửa đêm để có dữ liệu mới nhất).

---

## 6. URL & Settings

### `iot_monitor/urls.py`
```python
path("api/watershed/<int:zone_id>/weather/", WeatherForecastView.as_view(), name="weather-forecast"),
```

### `iot_monitor/settings.py`
```python
METEOBLUE_API_KEY = env("METEOBLUE_API_KEY", default="iVrpAt5b73joQGuW")
```

### `environment/site.env.example`
```env
METEOBLUE_API_KEY=your_key_here
```

---

## 7. UI — Bảng dự báo mưa

### 7.1) Luồng tương tác

```
[Bản đồ]
  User click polygon lưu vực
      → JS gọi GET /api/watershed/{id}/weather/
      → Hiện panel slide-in bên phải
      → Render bảng mưa theo model × giờ
      → (nếu loading) hiện spinner; fallback cache cũ nếu API chậm

[Panel lưu vực]
  ┌──────────────────────────────────────────────────────────┐
  │ 🌊 Lưu vực Sông Hồng                         [Đóng ×]  │
  │ Toạ độ dự báo: 21.02°N, 105.83°E  [Chấm mới ✎]         │
  ├──────────────────────────────────────────────────────────┤
  │       Thứ 5, 10/4    Thứ 6, 11/4   ...                  │
  │       00 01 02 03... 00 01 02 03...                      │
  ├──────────────────────────────────────────────────────────┤
  │ NEMS    ░░░██░░░     ░░░░░░░░                            │
  │ ECMWF   ░░███░░░     ░░░░░░░░                            │
  │ ICON    ░░░░░░░░     ░░░███░░                            │
  │ GFS     ░░░░░░░░     ░░██░░░░                            │
  │ ...                                                      │
  │ TB      ░░░█░░░░     ░░░░░░░░                            │
  └──────────────────────────────────────────────────────────┘
```

### 7.2) Màu gradient theo cường độ (mm/h)

| Ngưỡng     | Màu     | CSS                |
|------------|---------|--------------------|
| 0          | Trắng   | `#ffffff`          |
| 0.1–0.5    | Xanh nhạt | `#d4eeff`        |
| 0.5–2      | Xanh dương | `#7fbfff`       |
| 2–5        | Xanh đậm | `#2176ff`         |
| 5–10       | Tím      | `#7c3aed`          |
| 10–20      | Cam      | `#f59e0b`          |
| ≥ 20       | Đỏ đậm  | `#dc2626`          |

### 7.3) Tính Trung bình (hàng cuối)

Tính trung bình số học của 11 model tại mỗi giờ:
```js
const avg = models.precipitation[0].map((_, h) =>
  models.precipitation.reduce((s, m) => s + m[h], 0) / models.precipitation.length
);
```

### 7.4) Nút "Chấm điểm dự báo"

- Bật chế độ crosshair trên bản đồ (`cursor: crosshair`)
- User click → lấy `[lng, lat]` → gọi `PATCH /api/watershed/{id}/`  
  với body `{ "forecast_lat": lat, "forecast_lon": lon }`
- Sau đó fetch lại dữ liệu thời tiết tại điểm mới
- Hiện marker trên bản đồ để biết điểm đang được dùng

---

## 8. Danh sách file cần tạo / chỉnh sửa

### Tạo mới
| File | Mô tả |
|------|-------|
| `station/models/weather.py` | Model `WeatherForecast` |
| `station/services/__init__.py` | Package init |
| `station/services/weather_service.py` | Logic fetch + upsert |
| `station/views/weather.py` | API endpoint |
| `station/management/commands/fetch_weather.py` | Cron command |
| `station/migrations/0025_weatherforecast_watershed_forecast_coords.py` | Migration |

### Chỉnh sửa
| File | Thay đổi |
|------|---------|
| `station/models/watershed.py` | Thêm `forecast_lat`, `forecast_lon` |
| `station/models/__init__.py` | Import `WeatherForecast` |
| `iot_monitor/urls.py` | Thêm URL `/api/watershed/<id>/weather/` |
| `iot_monitor/settings.py` | Thêm `METEOBLUE_API_KEY` |
| `environment/site.env.example` | Thêm `METEOBLUE_API_KEY=` |
| `station/views/watershed.py` | Thêm xử lý PATCH `forecast_lat/lon` |
| `templates/monitor/stations-map.html` | Thêm panel + bảng mưa HTML |
| `resources/assets/js/stations-map.js` | Thêm click handler + fetch + render table |

---

## 9. Thứ tự implement

```
1. station/models/watershed.py      — thêm 2 fields
2. station/models/weather.py        — tạo WeatherForecast
3. station/models/__init__.py       — import
4. migration 0025                   — python manage.py makemigrations station
5. station/services/weather_service.py — core logic
6. station/views/weather.py         — API endpoint
7. iot_monitor/urls.py              — đăng ký URL
8. station/management/commands/fetch_weather.py — test thủ công
9. stations-map.html                — panel HTML
10. stations-map.js                 — JS fetch + render table + crosshair mode
```

---

## 10. Yêu cầu từ user (ghi lại)

- Bảng mưa giống giao diện **WeatherPlus IFC**: hàng = model, cột = giờ, màu gradient xanh→đỏ theo cường độ
- Chỉ hiện **lượng mưa** (precipitation) là chính; các biến khác (nhiệt độ, gió) có thể làm sau
- Click lưu vực trên bản đồ → trigger (lazy hoặc đã có cache)
- **Cron 00:05** chạy hàng đêm cho tất cả lưu vực đã có `forecast_lat/lon`
- Point "Chấm điểm dự báo": crosshair click sau khi vẽ xong polygon
- Nếu zone chưa có `forecast_lat/lon` → tự tính centroid polygon làm điểm mặc định
- Hiển thị 4 ngày (hôm nay + 3), chia tab hoặc cuộn ngang theo ngày

---

*Tài liệu này tổng hợp plan đã thảo luận. Sau khi xác nhận, implement theo thứ tự mục 9.*
