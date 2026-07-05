import logging
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseNotAllowed, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import TemplateView

from ..models import (
    Profile,
    Station,
    AnalogChannelConfig,
    DigitalInputConfig,
    EncoderChannelConfig,
    RS485Bus1SensorConfig,
    RS485Bus2SensorConfig,
    ModbusTcpSensorConfig,
    IEC62056SensorConfig,
)
from mqtt_service.device_manager import register_device, delete_device
from mqtt_service.config_publisher import push_station_config

logger = logging.getLogger("station")


def _can_write_sensor(user):
    if user.is_superuser:
        return True
    profile = getattr(user, "profile", None)
    if not profile:
        return False
    return profile.has_role(Profile.ROLE_ENGINEER)


def _ensure_fixed_channels(station):
    """Tự tạo bản ghi config cho kênh cố định nếu chưa có."""
    for code, _ in AnalogChannelConfig.CHANNEL_CHOICES:
        AnalogChannelConfig.objects.get_or_create(
            station=station, channel_code=code,
        )
    for code, _ in EncoderChannelConfig.CHANNEL_CHOICES:
        EncoderChannelConfig.objects.get_or_create(
            station=station, channel_code=code,
        )
    for code, _ in DigitalInputConfig.CHANNEL_CHOICES:
        DigitalInputConfig.objects.get_or_create(
            station=station, channel_code=code,
        )


def _safe_decimal(value):
    if not value:
        return None
    try:
        return Decimal(value)
    except (InvalidOperation, ValueError):
        return None


class StationSensorConfigView(LoginRequiredMixin, TemplateView):
    template_name = "station/sensor-config.html"
    login_url = reverse_lazy("login")

    def dispatch(self, request, *args, **kwargs):
        if request.method not in ('GET', 'POST'):
            return HttpResponseNotAllowed(['GET', 'POST'])
        self.station = get_object_or_404(Station, pk=kwargs["pk"])
        _ensure_fixed_channels(self.station)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["station"] = self.station
        ctx["segment"] = "sensor-config"
        ctx["analog_sensors"] = self.station.analog_channels.all()
        ctx["encoder_sensors"] = self.station.encoder_channels.all()
        ctx["rain_sensors"] = self.station.digital_inputs.all()
        ctx["modbus_bus1_sensors"] = self.station.rs485_bus1_sensors.all()
        ctx["modbus_bus2_sensors"] = self.station.rs485_bus2_sensors.all()
        ctx["tcp_sensors"] = self.station.modbus_tcp_sensors.all()
        ctx["iec62056_sensors"] = self.station.iec62056_sensors.all()
        return ctx

    # ── POST dispatcher ─────────────────────────────────
    def post(self, request, *args, **kwargs):
        if not _can_write_sensor(request.user):
            messages.error(request, "Bạn không đủ quyền chỉnh sửa cấu hình.")
            return redirect("station-sensor-config", pk=self.station.pk)

        action = request.POST.get("action", "")
        handler = {
            "save_analog": self._save_fixed_channels,
            "save_encoder": self._save_fixed_channels,
            "save_rain": self._save_fixed_channels,
            "save_modbus_bus1": self._save_modbus,
            "save_modbus_bus2": self._save_modbus,
            "save_tcp": self._save_tcp,
            "save_iec62056": self._save_iec62056,
            "add_modbus": self._add_modbus,
            "add_tcp": self._add_tcp,
            "add_iec62056": self._add_iec62056,
            "delete_dynamic": self._delete_dynamic,
            "reregister_mqtt": self._reregister_mqtt,
            "toggle_debug": self._toggle_debug,
        }.get(action)

        if handler:
            handler(request, action)
        else:
            messages.error(request, f"Hành động không hợp lệ: {action}")

        # Push config xuống trạm qua MQTT sau khi thay đổi
        if handler and action != "reregister_mqtt":
            try:
                push_station_config(self.station)
            except Exception as e:
                logger.warning("Push config MQTT lỗi: %s", e)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            stored = messages.get_messages(request)
            msgs = [{"level": m.tags, "text": m.message} for m in stored]
            return JsonResponse({"ok": True, "messages": msgs})

        return redirect("station-sensor-config", pk=self.station.pk)

    # ── Save kênh cố định (Analog / Encoder / Rain-DI) ──
    def _save_fixed_channels(self, request, action):
        qs_map = {
            "save_analog": self.station.analog_channels.all(),
            "save_encoder": self.station.encoder_channels.all(),
            "save_rain": self.station.digital_inputs.all(),
        }
        label_map = {
            "save_analog": "Analog",
            "save_encoder": "Encoder",
            "save_rain": "Rain",
        }
        queryset = qs_map[action]
        for sensor in queryset:
            sid = str(sensor.id)
            sensor.display_name = request.POST.get(f"name_{sid}", sensor.display_name)
            sensor.unit = request.POST.get(f"unit_{sid}", sensor.unit)
            sensor.calc_mode = request.POST.get(f"calc_mode_{sid}", sensor.calc_mode)
            sensor.weight = _safe_decimal(request.POST.get(f"weight_{sid}"))
            sensor.x1 = _safe_decimal(request.POST.get(f"x1_{sid}"))
            sensor.y1 = _safe_decimal(request.POST.get(f"y1_{sid}"))
            sensor.x2 = _safe_decimal(request.POST.get(f"x2_{sid}"))
            sensor.y2 = _safe_decimal(request.POST.get(f"y2_{sid}"))
            sensor.is_active = True  # luôn kích hoạt; toggle đã bỏ ở UI
            sensor.save()
        messages.success(request, f"Đã lưu cấu hình {label_map[action]}.")

    # ── Save kênh Modbus (Bus1/ Bus2) ───────────────────
    def _save_modbus(self, request, action):
        qs_map = {
            "save_modbus_bus1": self.station.rs485_bus1_sensors.all(),
            "save_modbus_bus2": self.station.rs485_bus2_sensors.all(),
        }
        label_map = {
            "save_modbus_bus1": "RS485-1",
            "save_modbus_bus2": "RS485-2",
        }
        queryset = qs_map[action]
        for sensor in queryset:
            sid = str(sensor.id)
            sensor.sensor_name = request.POST.get(f"name_{sid}", sensor.sensor_name)
            sensor.unit = request.POST.get(f"unit_{sid}", sensor.unit)
            raw_slave = request.POST.get(f"slave_{sid}")
            if raw_slave and raw_slave.isdigit():
                sensor.slave_id = int(raw_slave)
            raw_addr = request.POST.get(f"addr_{sid}")
            if raw_addr and raw_addr.isdigit():
                sensor.register_address = int(raw_addr)
            fc = request.POST.get(f"fc_{sid}")
            if fc in ("03", "04"):
                sensor.function_code = fc
            dtype = request.POST.get(f"dtype_{sid}")
            if dtype in ("int16", "uint16", "int32", "uint32", "float32", "float64"):
                sensor.data_type = dtype
            reg_order = request.POST.get(f"registerorder_{sid}")
            if reg_order in ("BE", "LE", "MBE", "MLE"):
                sensor.register_order = reg_order
            raw_poll = request.POST.get(f"poll_{sid}")
            if raw_poll and raw_poll.isdigit():
                sensor.poll_interval_sec = max(1, int(raw_poll))
            sensor.calc_mode = request.POST.get(f"calc_mode_{sid}", sensor.calc_mode)
            sensor.weight = _safe_decimal(request.POST.get(f"weight_{sid}"))
            sensor.x1 = _safe_decimal(request.POST.get(f"x1_{sid}"))
            sensor.y1 = _safe_decimal(request.POST.get(f"y1_{sid}"))
            sensor.x2 = _safe_decimal(request.POST.get(f"x2_{sid}"))
            sensor.y2 = _safe_decimal(request.POST.get(f"y2_{sid}"))
            sensor.is_active = True  # luôn kích hoạt; toggle đã bỏ ở UI
            sensor.save()
        messages.success(request, f"Đã lưu cấu hình {label_map[action]}.")

    # ── Thêm sensor Modbus ──────────────────────────────
    def _add_modbus(self, request, action):
        bus_name = request.POST.get("bus_name", "")
        sensor_name = request.POST.get("modbus_name", "").strip()
        unit = request.POST.get("modbus_unit", "").strip()
        raw_slave = request.POST.get("slave_id", "1")
        raw_addr = request.POST.get("register_address", "0")

        slave_id = int(raw_slave) if raw_slave.isdigit() else 1
        register_address = int(raw_addr) if raw_addr.isdigit() else 0

        ModelClass = RS485Bus1SensorConfig if bus_name == "RS485-1" else RS485Bus2SensorConfig

        if ModelClass.objects.filter(
            station=self.station,
            slave_id=slave_id,
            function_code="03",
            register_address=register_address,
        ).exists():
            messages.error(
                request,
                f"Sensor {bus_name} slave={slave_id} addr={register_address} đã tồn tại.",
            )
            return

        ModelClass.objects.create(
            station=self.station,
            sensor_name=sensor_name or f"Sensor {bus_name}",
            unit=unit,
            slave_id=slave_id,
            register_address=register_address,
            is_active=True,
            )
        messages.success(request, f"Đã thêm sensor {bus_name}.")

    # ── Save kênh TCP ───────────────────────────────────
    def _save_tcp(self, request, action):
        for sensor in self.station.modbus_tcp_sensors.all():
            sid = str(sensor.id)
            sensor.sensor_name = request.POST.get(f"name_{sid}", sensor.sensor_name)
            sensor.unit = request.POST.get(f"unit_{sid}", sensor.unit)
            host = request.POST.get(f"host_{sid}", "").strip()
            if host:
                sensor.host = host
            raw_port = request.POST.get(f"port_{sid}")
            if raw_port and raw_port.isdigit():
                sensor.port = int(raw_port)
            raw_slave = request.POST.get(f"slave_{sid}")
            if raw_slave and raw_slave.isdigit():
                sensor.slave_id = int(raw_slave)
            raw_addr = request.POST.get(f"addr_{sid}")
            if raw_addr and raw_addr.isdigit():
                sensor.register_address = int(raw_addr)
            fc = request.POST.get(f"fc_{sid}")
            if fc in ("03", "04"):
                sensor.function_code = fc
            dtype = request.POST.get(f"dtype_{sid}")
            if dtype in ("int16", "uint16", "int32", "uint32", "float32", "float64"):
                sensor.data_type = dtype
            reg_order = request.POST.get(f"registerorder_{sid}")
            if reg_order in ("BE", "LE", "MBE", "MLE"):
                sensor.register_order = reg_order
            raw_poll = request.POST.get(f"poll_{sid}")
            if raw_poll and raw_poll.isdigit():
                sensor.poll_interval_sec = max(1, int(raw_poll))
            sensor.calc_mode = request.POST.get(f"calc_mode_{sid}", sensor.calc_mode)
            sensor.weight = _safe_decimal(request.POST.get(f"weight_{sid}"))
            sensor.x1 = _safe_decimal(request.POST.get(f"x1_{sid}"))
            sensor.y1 = _safe_decimal(request.POST.get(f"y1_{sid}"))
            sensor.x2 = _safe_decimal(request.POST.get(f"x2_{sid}"))
            sensor.y2 = _safe_decimal(request.POST.get(f"y2_{sid}"))
            sensor.is_active = True  # luôn kích hoạt; toggle đã bỏ ở UI
            sensor.save()
        messages.success(request, "Đã lưu cấu hình Modbus TCP.")

    # ── Thêm sensor TCP ─────────────────────────────────
    def _add_tcp(self, request, action):
        sensor_name = request.POST.get("tcp_name", "").strip()
        unit = request.POST.get("tcp_unit", "").strip()
        host = request.POST.get("tcp_host", "").strip()
        raw_port = request.POST.get("tcp_port", "502")
        raw_slave = request.POST.get("slave_id", "1")
        raw_addr = request.POST.get("register_address", "0")

        if not host:
            messages.error(request, "Host/IP không được để trống.")
            return

        port = int(raw_port) if raw_port.isdigit() else 502
        slave_id = int(raw_slave) if raw_slave.isdigit() else 1
        register_address = int(raw_addr) if raw_addr.isdigit() else 0

        if ModbusTcpSensorConfig.objects.filter(
            station=self.station,
            slave_id=slave_id,
            function_code="03",
            register_address=register_address,
        ).exists():
            messages.error(
                request,
                f"Sensor TCP slave={slave_id} addr={register_address} đã tồn tại.",
            )
            return

        ModbusTcpSensorConfig.objects.create(
            station=self.station,
            sensor_name=sensor_name or "Sensor TCP",
            unit=unit,
            host=host,
            port=port,
            is_active=True,
            slave_id=slave_id,
            register_address=register_address,
        )
        messages.success(request, "Đã thêm sensor Modbus TCP.")

    # ── Save kênh IEC62056 ──────────────────────────────
    def _save_iec62056(self, request, action):
        for sensor in self.station.iec62056_sensors.all():
            sid = str(sensor.id)
            sensor.sensor_name = request.POST.get(f"name_{sid}", sensor.sensor_name)
            sensor.unit = request.POST.get(f"unit_{sid}", sensor.unit)
            obis = request.POST.get(f"obis_{sid}", "").strip()
            if obis:
                sensor.obis_code = obis
            meter = request.POST.get(f"meter_address_{sid}", "").strip()
            sensor.meter_address = meter
            sensor.calc_mode = request.POST.get(f"calc_mode_{sid}", sensor.calc_mode)
            sensor.weight = _safe_decimal(request.POST.get(f"weight_{sid}"))
            sensor.x1 = _safe_decimal(request.POST.get(f"x1_{sid}"))
            sensor.y1 = _safe_decimal(request.POST.get(f"y1_{sid}"))
            sensor.x2 = _safe_decimal(request.POST.get(f"x2_{sid}"))
            sensor.y2 = _safe_decimal(request.POST.get(f"y2_{sid}"))
            sensor.is_active = True  # luôn kích hoạt; toggle đã bỏ ở UI
            sensor.save()
        messages.success(request, "Đã lưu cấu hình IEC 62056.")

    # ── Thêm sensor IEC62056 ────────────────────────────
    def _add_iec62056(self, request, action):
        sensor_name = request.POST.get("iec_name", "").strip()
        unit = request.POST.get("iec_unit", "").strip()
        obis_code = request.POST.get("obis_code", "").strip()
        meter_address = request.POST.get("meter_address", "").strip()
        raw_baudrate = request.POST.get("baudrate", "9600")

        if not obis_code:
            messages.error(request, "OBIS Code không được để trống.")
            return

        baudrate = int(raw_baudrate) if raw_baudrate.isdigit() else 9600

        if IEC62056SensorConfig.objects.filter(
            station=self.station,
            obis_code=obis_code,
        ).exists():
            messages.error(
                request,
                f"Sensor IEC62056 OBIS={obis_code} đã tồn tại.",
            )
            return

        IEC62056SensorConfig.objects.create(
            station=self.station,
            sensor_name=sensor_name or "Sensor IEC",
            unit=unit,
            obis_code=obis_code,
            meter_address=meter_address,
            baudrate=baudrate,
        )
        messages.success(request, "Đã thêm sensor IEC 62056.")

    # ── Xóa sensor động (RS485/TCP/IEC) ─────────────────
    def _delete_dynamic(self, request, action):
        sensor_id = request.POST.get("sensor_id")
        bus_name = request.POST.get("bus_name", "")
        model_map = {
            "RS485-1": RS485Bus1SensorConfig,
            "RS485-2": RS485Bus2SensorConfig,
            "TCP": ModbusTcpSensorConfig,
            "IEC62056": IEC62056SensorConfig,
        }
        ModelClass = model_map.get(bus_name)
        if not ModelClass:
            messages.error(request, f"Loại kênh không hợp lệ: {bus_name}")
            return
        deleted, _ = ModelClass.objects.filter(
            pk=sensor_id, station=self.station,
        ).delete()
        if deleted:
            messages.success(request, "Đã xóa sensor.")
        else:
            messages.error(request, "Không tìm thấy sensor để xóa.")

    # ── Re-register MQTT device ──────────────────────────
    def _reregister_mqtt(self, request, action):
        device_id = self.station.device_id
        # Xóa client cũ (nếu có), bỏ qua lỗi
        delete_device(device_id)
        # Dùng lại password hiện tại, chỉ sinh mới nếu chưa có
        current_pass = self.station.mqtt_password
        if not current_pass:
            from mqtt_service.device_manager import _generate_device_password
            current_pass = _generate_device_password()
            self.station.mqtt_password = current_pass
            self.station.save(update_fields=["mqtt_password"])
        # Tạo lại trên broker
        ok = register_device(device_id, current_pass)
        if ok:
            messages.success(
                request,
                f"Đã đăng ký lại MQTT cho {device_id}.",
            )
        else:
            messages.error(
                request,
                "Không thể đăng ký MQTT. Kiểm tra kết nối broker.",
            )

    # ── Toggle debug mode ────────────────────────────
    def _toggle_debug(self, request, action):
        self.station.debug_mode = not self.station.debug_mode
        self.station.save(update_fields=["debug_mode"])
        state = "BẬT" if self.station.debug_mode else "TẮT"
        messages.success(request, f"Chế độ debug: {state}")

    def _disable_debug(self, request, action):
        """Tắt debug (gọi khi user rời trang / F5)."""
        if self.station.debug_mode:
            self.station.debug_mode = False
            self.station.save(update_fields=["debug_mode"])
