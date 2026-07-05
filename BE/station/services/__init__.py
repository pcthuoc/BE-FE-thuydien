import logging
from datetime import date, timedelta

import requests
from django.conf import settings

from station.models.watershed import WatershedZone
from station.models.weather import WeatherForecast, PrecipForecast

logger = logging.getLogger(__name__)

METEOBLUE_URL = "https://my.meteoblue.com/packages/basic-1h_basic-day_multimodel-1h"
HOURS_PER_DAY = 24
FORECAST_DAYS = 4


def _get_forecast_point(zone: WatershedZone):
    """Trả về (lat, lon). Nếu chưa chấm điểm thì tính centroid polygon."""
    if zone.forecast_lat is not None and zone.forecast_lon is not None:
        return float(zone.forecast_lat), float(zone.forecast_lon)
    coords = zone.coordinates  # list of [lng, lat]
    lats = [p[1] for p in coords]
    lngs = [p[0] for p in coords]
    return sum(lats) / len(lats), sum(lngs) / len(lngs)


def _merge_from_cache(zone, today) -> dict | None:
    """Reconstruct full 4-day data by merging per-day DB rows."""
    all_days = []
    for d in range(FORECAST_DAYS):
        row = WeatherForecast.objects.filter(
            zone=zone, forecast_date=today + timedelta(days=d)
        ).first()
        if row:
            all_days.append(row.hourly_data)

    if not all_days:
        return None

    models_list = all_days[0].get('models', [])
    sample = all_days[0]

    # Determine which keys are per-model (list of lists) vs flat
    per_model_keys = []
    flat_keys = []
    for key, val in sample.items():
        if key in ('models', 'time'):
            continue
        if val and isinstance(val[0], list):
            per_model_keys.append(key)
        elif isinstance(val, list):
            flat_keys.append(key)

    merged: dict = {'models': models_list, 'time': []}
    for k in per_model_keys:
        merged[k] = [[] for _ in models_list]
    for k in flat_keys:
        merged[k] = []

    for day in all_days:
        merged['time'].extend(day.get('time', []))
        for k in per_model_keys:
            day_val = day.get(k, [])
            for mi in range(len(models_list)):
                merged[k][mi].extend(day_val[mi] if mi < len(day_val) else [])
        for k in flat_keys:
            merged[k].extend(day.get(k, []))

    return merged


def fetch_and_store(zone: WatershedZone, force: bool = False) -> dict | None:
    """
    Fetch Meteoblue multimodel cho zone.
    - force=False: nếu đã có bản ghi hôm nay → trả về cache, không gọi API.
    - force=True:  luôn gọi API (dùng bởi management command cron).
    Trả về dict { models, time, precipitation } cho 4 ngày, hoặc None nếu lỗi
    và không có cache cũ.
    """
    today = date.today()

    if not force:
        existing = WeatherForecast.objects.filter(zone=zone, forecast_date=today).first()
        if existing:
            return _merge_from_cache(zone, today)

    lat, lon = _get_forecast_point(zone)
    params = {
        "apikey": settings.METEOBLUE_API_KEY,
        "lat": round(lat, 6),
        "lon": round(lon, 6),
        "format": "json",
        "forecast_days": FORECAST_DAYS,
    }

    try:
        resp = requests.get(METEOBLUE_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if 'multimodel' not in data or 'models' not in data.get('metadata', {}):
            raise ValueError("Unexpected API response: missing multimodel/metadata.models keys")
    except Exception as exc:
        logger.error("Meteoblue fetch failed for zone %s: %s", zone.name, exc)
        # Fallback: trả về cache cũ nhất nếu có
        fallback = WeatherForecast.objects.filter(zone=zone, forecast_date=today).first()
        return fallback.hourly_data if fallback else None

    models_list = data["metadata"]["models"]
    mm_1h = data["multimodel"]["data_1h"]
    time_axis = mm_1h["time"]  # list[97]

    keys_to_store = ["precipitation", "temperature", "windspeed", "cloudcover", "relativehumidity"]

    # Upsert dòng cho từng ngày trong 4 ngày forecast
    for day_offset in range(FORECAST_DAYS):
        forecast_date = today + timedelta(days=day_offset)
        start = day_offset * HOURS_PER_DAY
        end = start + HOURS_PER_DAY

        day_data = {
            "models": models_list,
            "time": time_axis[start:end],
        }
        for key in keys_to_store:
            if key in mm_1h and isinstance(mm_1h[key], list):
                raw = mm_1h[key]
                # Có thể là list[11][97] (per-model) hoặc list[97] (aggregate)
                if raw and isinstance(raw[0], list):
                    day_data[key] = [m[start:end] for m in raw]
                else:
                    day_data[key] = raw[start:end]

        # Tính trung bình precipitation theo giờ qua tất cả model
        precip_per_model = day_data.get("precipitation", [])
        if precip_per_model and isinstance(precip_per_model[0], list):
            n_hours = len(precip_per_model[0])
            day_data["precipitation_avg"] = [
                round(
                    sum(precip_per_model[m][h] for m in range(len(precip_per_model))
                        if precip_per_model[m][h] is not None)
                    / max(1, sum(1 for m in range(len(precip_per_model))
                                 if precip_per_model[m][h] is not None)),
                    3,
                )
                for h in range(n_hours)
            ]

        WeatherForecast.objects.update_or_create(
            zone=zone,
            forecast_date=forecast_date,
            defaults={"hourly_data": day_data},
        )

    # Trả về full 4 ngày để render ngay
    full_data: dict = {
        "models": models_list,
        "time": time_axis,
    }
    for key in keys_to_store:
        if key in mm_1h and isinstance(mm_1h[key], list):
            full_data[key] = mm_1h[key]

    return full_data


# ──────────────────────────────────────────────────────────────────────────────
# Mưa 15 phút — multimodelprecipitation-15min (8000 credits/lần)
# ──────────────────────────────────────────────────────────────────────────────

METEOBLUE_URL_15MIN = "https://my.meteoblue.com/packages/multimodelprecipitation-15min"
STEPS_PER_DAY = 96  # 24h × 4


def fetch_precip_15min(zone: WatershedZone, days: int = 4, force: bool = False) -> bool:
    """
    Fetch dự báo mưa 15 phút từ Meteoblue multimodelprecipitation-15min.

    Response structure:
    {
        "metadata": {"models": ["ICON", "GFS05", ...]},
        "data_xmin": {
            "time": [...],   # days×96 + 1 timestamps
            "mean": [...],   # trung bình sẵn từ Meteoblue
            "icon": [...],   # từng model là 1 key riêng
            ...
        }
    }
    """
    from datetime import date, timedelta

    today = date.today()

    if not force:
        existing = PrecipForecast.objects.filter(zone=zone, forecast_date=today).first()
        if existing:
            return True

    lat, lon = _get_forecast_point(zone)
    params = {
        "apikey": settings.METEOBLUE_API_KEY,
        "lat": round(lat, 6),
        "lon": round(lon, 6),
        "format": "json",
        "forecast_days": days,
    }

    try:
        resp = requests.get(METEOBLUE_URL_15MIN, params=params, timeout=20)
        resp.raise_for_status()
        data = resp.json()

        dx = data.get("data_xmin", {})
        time_axis = dx.get("time", [])
        mean_vals = dx.get("mean", [])
        models_list = data.get("metadata", {}).get("models", [])

        # Các key model riêng lẻ (bỏ key không phải model)
        _skip = {"time", "mean", "min", "max", "standarddeviation"}
        model_keys = [k for k in dx if k not in _skip and not k.startswith("p")]

        if not time_axis or not mean_vals:
            raise ValueError("Missing time or mean in data_xmin response")

    except Exception as exc:
        logger.error("fetch_precip_15min failed for zone %s: %s", zone.name, exc)
        return False

    for day_offset in range(days):
        forecast_date = today + timedelta(days=day_offset)
        s = day_offset * STEPS_PER_DAY
        e = s + STEPS_PER_DAY

        day_times = time_axis[s:e]
        if not day_times:
            continue

        day_mean = [round(v, 4) if v is not None else 0.0 for v in mean_vals[s:e]]

        # Lưu từng model để sau này phân tích spread nếu cần
        day_models = {
            k: dx[k][s:e] for k in model_keys if k in dx
        }

        PrecipForecast.objects.update_or_create(
            zone=zone,
            forecast_date=forecast_date,
            defaults={
                "data": {
                    "models": models_list,
                    "time": day_times,
                    "precip_avg": day_mean,
                    "precip_models": day_models,
                }
            },
        )

    return True
