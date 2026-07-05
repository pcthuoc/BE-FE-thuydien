import re

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView

from ..models import (
    CalculatedReading, CalculatedValue, Station, SensorReading, StationSensor,
    AnalogChannelConfig, EncoderChannelConfig, RS485Bus1SensorConfig,
    RS485Bus2SensorConfig,
)


# Map template key → CalculatedValue.code
DATA_KEY_MAP = {
    "Q_vao": "Q_vao_ho",
    "Q_vao_tbt": "Q_vao_tbt",
    "Q_vao_db": "Q_vao_dubao",
    "Z_ho": "Z_ho",
    "V": "V_ho",
    "Z_ha_luu": "Z_haluu",
    "Q_H1": "Q_H1",
    "Q_H2": "Q_H2",
    "Q_Tran": "Q_tran_td",
    "A_XTT": "A_XTT_tt",
    "Q_XTT": "Q_XTT_tt",
    "A_XTT_tt": "A_XTT_tt",
    "Q_XTT_tt": "Q_XTT_tt",
}

# Giữ cho user.py import không bị vỡ
RAIN_CODES = ["Mua_1", "Mua_2"]


def _get_rain_station_cvs():
    """Lấy danh sách CV trạm mưa động từ DB (code dạng Mua_1, Mua_2, ...)."""
    return (
        CalculatedValue.objects
        .filter(code__regex=r'^Mua_\d+$', is_active=True)
        .order_by('display_order', 'code')
    )


class MonitorView(LoginRequiredMixin, TemplateView):
    template_name = "monitor/detail.html"
    login_url = reverse_lazy("login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["segment"] = "monitor"

        # Build data dict: latest reading per calculated value
        data = {}
        for tpl_key, cv_code in DATA_KEY_MAP.items():
            reading = (
                CalculatedReading.objects
                .filter(calculated_value__code=cv_code)
                .select_related("calculated_value")
                .order_by("-measured_at")
                .first()
            )
            if reading:
                data[tpl_key] = {
                    "value": reading.result_value,
                    "time": reading.measured_at,
                }
            else:
                data[tpl_key] = None

        # Tổng hợp (tạm tính từ readings có sẵn)
        q_h1 = data.get("Q_H1")
        q_h2 = data.get("Q_H2")
        if q_h1 or q_h2:
            total = (q_h1["value"] if q_h1 else 0) + (q_h2["value"] if q_h2 else 0)
            latest_time = (q_h1 or q_h2)["time"]
            data["Q_phat"] = {"value": total, "time": latest_time}

        q_tran = data.get("Q_Tran")
        q_xtt = data.get("Q_XTT")
        if q_tran or q_xtt:
            total = (q_tran["value"] if q_tran else 0) + (q_xtt["value"] if q_xtt else 0)
            latest_time = (q_tran or q_xtt)["time"]
            data["Q_xa"] = {"value": total, "time": latest_time}

        q_xtt_tt = data.get("Q_XTT_tt")
        data["Q_ha_du"] = q_xtt_tt

        context["data"] = data

        # Rain stations — dynamic từ DB (Mua_1, Mua_2, ...)
        rain_stations = []
        for cv in _get_rain_station_cvs():
            reading = (
                CalculatedReading.objects
                .filter(calculated_value=cv)
                .order_by("-measured_at")
                .first()
            )
            rain_stations.append({
                "name": cv.name,
                "value": float(reading.result_value) if reading else 0.0,
                "time": reading.measured_at if reading else None,
            })

        # Rain summary — trung bình các trạm đang online (có reading)
        online = [r for r in rain_stations if r["time"] is not None]
        if online:
            avg_rain = sum(r["value"] for r in online) / len(online)
            latest_time = max(r["time"] for r in online)
            data["rain_24h"] = {"value": round(avg_rain, 1), "time": latest_time, "unit": "mm"}

        context["rain_stations"] = rain_stations

        return context


class StationsDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "monitor/stations-dashboard.html"
    login_url = reverse_lazy("login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["segment"] = "stations-dashboard"

        stations = Station.objects.all().order_by("province_code", "name")
        now = timezone.now()
        offline_threshold = now - timezone.timedelta(minutes=10)

        total_online = 0
        total_warning = 0
        total_offline = 0

        provinces_map = {}
        for st in stations:
            # Determine status
            if st.station_status == Station.STATION_STATUS_MAINTENANCE:
                status = "warning"
                status_label = "Bảo trì"
                total_warning += 1
            elif st.last_seen_at and st.last_seen_at >= offline_threshold:
                status = "online"
                status_label = "Online"
                total_online += 1
            else:
                status = "offline"
                status_label = "Offline"
                total_offline += 1

            # Latest readings có data thực (mới nhất lên đầu)
            latest_readings = (
                SensorReading.objects
                .filter(station=st, real_value__isnull=False)
                .order_by("-measured_at")[:20]
            )
            sensor_readings = []
            for r in latest_readings:
                # Tìm display_name từ config
                display_name = f"{r.channel_type} {r.channel_code}"
                unit = ""
                if r.channel_type == "analog":
                    cfg = AnalogChannelConfig.objects.filter(
                        station=st, channel_code=r.channel_code).first()
                    if cfg:
                        display_name = cfg.display_name or cfg.get_channel_code_display()
                        unit = cfg.unit
                elif r.channel_type == "encoder":
                    cfg = st.encoder_channels.filter(channel_code=r.channel_code).first()
                    if cfg:
                        display_name = cfg.display_name or cfg.get_channel_code_display()
                        unit = cfg.unit
                elif r.channel_type == "di":
                    cfg = st.digital_inputs.filter(channel_code=r.channel_code).first()
                    if cfg:
                        display_name = cfg.display_name or cfg.get_channel_code_display()
                        unit = cfg.unit
                elif r.channel_type in ("rs485_1", "rs485_2", "tcp"):
                    parts = r.channel_code.split(":")
                    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                        slave_id = int(parts[0])
                        register_address = int(parts[1])
                        if r.channel_type == "rs485_1":
                            cfg = RS485Bus1SensorConfig.objects.filter(
                                station=st, slave_id=slave_id,
                                register_address=register_address).first()
                        elif r.channel_type == "rs485_2":
                            cfg = RS485Bus2SensorConfig.objects.filter(
                                station=st, slave_id=slave_id,
                                register_address=register_address).first()
                        else:
                            from station.models.sensor import ModbusTcpSensorConfig
                            cfg = ModbusTcpSensorConfig.objects.filter(
                                station=st, slave_id=slave_id,
                                register_address=register_address).first()
                        if cfg:
                            display_name = cfg.sensor_name
                            unit = cfg.unit

                sensor_readings.append({
                    "code": r.channel_code,
                    "type": r.channel_type,
                    "name": display_name,
                    "raw_value": r.raw_value,
                    "value": r.real_value,
                    "unit": unit,
                    "last_update": r.measured_at,
                })

            total_sensors = (
                AnalogChannelConfig.objects.filter(station=st, is_active=True).count()
                + st.encoder_channels.filter(is_active=True).count()
                + st.digital_inputs.filter(is_active=True).count()
                + RS485Bus1SensorConfig.objects.filter(station=st, is_active=True).count()
                + RS485Bus2SensorConfig.objects.filter(station=st, is_active=True).count()
            )
            active_sensors = len(set(
                r["code"] for r in sensor_readings
            ))

            province_name = st.get_province_code_display()
            if province_name not in provinces_map:
                provinces_map[province_name] = []

            provinces_map[province_name].append({
                "id": st.id,
                "name": st.name,
                "device_id": st.device_id,
                "province": province_name,
                "plant_code": st.plant_code,
                "status": status,
                "status_label": status_label,
                "total_sensors": total_sensors,
                "sensors_online": active_sensors if status == "online" else 0,
                "sensor_readings": sensor_readings,
            })

        provinces = [
            {"name": name, "stations": stns}
            for name, stns in provinces_map.items()
        ]

        context["provinces"] = provinces
        context["total_stations"] = stations.count()
        context["total_online"] = total_online
        context["total_warning"] = total_warning
        context["total_offline"] = total_offline
        return context


class StationsMapView(LoginRequiredMixin, TemplateView):
    """Bản đồ Goong hiển thị vị trí các trạm."""
    template_name = "monitor/stations-map.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["segment"] = "stations-map"

        from django.conf import settings as dj_settings
        context["goong_maptiles_key"] = getattr(dj_settings, "GOONG_MAPTILES_KEY", "")

        now = timezone.now()
        offline_threshold = now - timezone.timedelta(minutes=10)

        stations = Station.objects.filter(is_active=True)
        stations_data = []
        for st in stations:
            if st.latitude is None or st.longitude is None:
                continue
            if st.station_status == Station.STATION_STATUS_MAINTENANCE:
                status = "warning"
            elif st.last_seen_at and st.last_seen_at >= offline_threshold:
                status = "online"
            else:
                status = "offline"

            stations_data.append({
                "id": st.id,
                "name": st.name,
                "device_id": st.device_id,
                "plant_code": st.plant_code,
                "province": st.get_province_code_display(),
                "lat": float(st.latitude),
                "lng": float(st.longitude),
                "status": status,
            })

        context["stations_data"] = stations_data
        return context
