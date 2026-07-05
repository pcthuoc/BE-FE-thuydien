"""
Station Workbench — trang cấu hình 2 cột (split-panel).

Cột trái: thông tin trạm + menu nhóm sensor (Analog, Encoder, DI, RS485, TCP, IEC).
Cột phải: panel cấu hình sensor tương ứng (load bằng AJAX, save bằng AJAX).

Tái sử dụng toàn bộ logic save/add/delete từ StationSensorConfigView.
"""

import hashlib
import json
import logging
import os
from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.conf import settings
from django.http import HttpResponseNotAllowed, JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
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
from .sensor import _can_write_sensor, _ensure_fixed_channels, _safe_decimal
from mqtt_service.config_publisher import push_station_config, send_cmd
from mqtt_service.device_manager import register_device, delete_device

logger = logging.getLogger("station")


class StationWorkbenchView(LoginRequiredMixin, TemplateView):
    """Trang workbench 2 cột cho 1 trạm."""
    template_name = "station/workbench.html"
    login_url = reverse_lazy("login")

    def dispatch(self, request, *args, **kwargs):
        if request.method not in ("GET", "POST"):
            return HttpResponseNotAllowed(["GET", "POST"])
        self.station = get_object_or_404(Station, pk=kwargs["pk"])
        _ensure_fixed_channels(self.station)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        s = self.station
        ctx["station"] = s
        ctx["segment"] = "station-workbench"

        # Đếm sensor từng nhóm để hiển thị badge
        ctx["counts"] = {
            "analog": s.analog_channels.filter(is_active=True).count(),
            "encoder": s.encoder_channels.filter(is_active=True).count(),
            "di": s.digital_inputs.filter(is_active=True).count(),
            "rs485_1": s.rs485_bus1_sensors.count(),
            "rs485_2": s.rs485_bus2_sensors.count(),
            "tcp": s.modbus_tcp_sensors.count(),
            "iec62056": s.iec62056_sensors.count(),
        }

        # Data cho panel (load tất cả, JS sẽ show/hide)
        ctx["analog_sensors"] = s.analog_channels.all()
        ctx["encoder_sensors"] = s.encoder_channels.all()
        ctx["rain_sensors"] = s.digital_inputs.all()
        ctx["modbus_bus1_sensors"] = s.rs485_bus1_sensors.all()
        ctx["modbus_bus2_sensors"] = s.rs485_bus2_sensors.all()
        ctx["tcp_sensors"] = s.modbus_tcp_sensors.all()
        ctx["iec62056_sensors"] = s.iec62056_sensors.all()

        # Province display
        ctx["province_choices"] = Station.PROVINCE_CHOICES

        # ── Last readings per channel (raw, real, ts) ──
        # Đọc snapshot trực tiếp từ StationSensor (cập nhật bởi signal post_save SensorReading)
        from station.models.calculated import StationSensor
        from django.utils import timezone as dj_tz
        import json

        last_readings = {}  # { "tcp": { "V1": {"raw": ..., "real": ..., "ts": ...} } }
        for ss in StationSensor.objects.filter(station=s):
            if ss.last_raw_value is None and ss.last_real_value is None:
                continue
            grp = last_readings.setdefault(ss.channel_type, {})
            local_ts = dj_tz.localtime(ss.last_measured_at) if ss.last_measured_at else None
            grp[ss.channel_code] = {
                "raw": float(ss.last_raw_value) if ss.last_raw_value is not None else None,
                "real": float(ss.last_real_value) if ss.last_real_value is not None else None,
                "ts": local_ts.strftime("%H:%M:%S %d/%m") if local_ts else "",
            }
        ctx["last_readings_json"] = json.dumps(last_readings, ensure_ascii=False)

        # Tự động tắt debug khi load trang (F5, truy cập mới)
        if s.debug_mode:
            s.debug_mode = False
            s.save(update_fields=["debug_mode"])
            # Push MQTT chạy nền — không chặn render trang
            import threading
            def _bg_push(station_id):
                try:
                    from station.models import Station
                    st = Station.objects.get(pk=station_id)
                    push_station_config(st)
                except Exception as e:
                    logger.warning("Push config (auto-off debug) lỗi: %s", e)
            threading.Thread(target=_bg_push, args=(s.id,), daemon=True).start()

        return ctx

    # ── POST: reuse logic từ sensor.py ───────────────────
    def post(self, request, *args, **kwargs):
        from .sensor import StationSensorConfigView

        # Delegate POST handling tới StationSensorConfigView
        delegate = StationSensorConfigView()
        delegate.station = self.station
        delegate.request = request
        delegate.kwargs = kwargs

        action = request.POST.get("action", "")

        handler = {
            "save_analog": delegate._save_fixed_channels,
            "save_encoder": delegate._save_fixed_channels,
            "save_rain": delegate._save_fixed_channels,
            "save_modbus_bus1": delegate._save_modbus,
            "save_modbus_bus2": delegate._save_modbus,
            "save_tcp": delegate._save_tcp,
            "save_iec62056": delegate._save_iec62056,
            "add_modbus": delegate._add_modbus,
            "add_tcp": delegate._add_tcp,
            "add_iec62056": delegate._add_iec62056,
            "delete_dynamic": delegate._delete_dynamic,
            "reregister_mqtt": delegate._reregister_mqtt,
            "toggle_debug": delegate._toggle_debug,
            "disable_debug": delegate._disable_debug,
            "sync_config": self._sync_config,
            "update_station": self._update_station,
            "upload_firmware": self._upload_firmware,
            "ota_update": self._ota_update,
        }.get(action)

        if not _can_write_sensor(request.user) and action != "update_station":
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": "Bạn không đủ quyền."}]})

        if handler:
            handler(request, action)
        else:
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": f"Hành động không hợp lệ: {action}"}]})

        # Push config qua MQTT
        if handler and action not in ("reregister_mqtt", "update_station", "upload_firmware", "ota_update"):
            try:
                push_station_config(self.station)
            except Exception as e:
                logger.warning("Push config MQTT lỗi: %s", e)

        # Always return JSON for workbench
        from django.contrib import messages as msg_module
        stored = msg_module.get_messages(request)
        msgs = [{"level": m.tags, "text": m.message} for m in stored]
        resp = {"ok": True, "messages": msgs}

        # Trả thêm firmware info sau upload để JS cập nhật DOM
        if action == "upload_firmware" and self.station.firmware_file:
            s = self.station
            resp["firmware"] = {
                "name": s.device_id + ".bin",
                "checksum": s.firmware_checksum or "",
                "uploaded_at": timezone.localtime(s.firmware_uploaded_at).strftime("%H:%M %d/%m/%Y") if s.firmware_uploaded_at else "",
            }

        return JsonResponse(resp)

    def _update_station(self, request, action):
        from django.contrib import messages
        if not _can_write_sensor(request.user):
            messages.error(request, "Bạn không đủ quyền cập nhật trạm.")
            return
        s = self.station
        s.name = request.POST.get("name", s.name)
        s.plant_code = request.POST.get("plant_code", s.plant_code)
        s.province_code = request.POST.get("province_code", s.province_code)
        lat = request.POST.get("latitude")
        lng = request.POST.get("longitude")
        if lat:
            s.latitude = _safe_decimal(lat)
        if lng:
            s.longitude = _safe_decimal(lng)
        s.save()
        messages.success(request, "Đã cập nhật thông tin trạm.")

    def _sync_config(self, request, action):
        from django.contrib import messages
        try:
            from mqtt_service.config_publisher import push_station_config
            ok = push_station_config(self.station)
            if ok:
                messages.success(request, "Đã đẩy cấu hình xuống device.")
            else:
                messages.warning(request, "Đã gửi nhưng device chưa xác nhận (timeout).")
        except Exception as e:
            messages.error(request, f"Lỗi đồng bộ cấu hình: {e}")

    # ── OTA Firmware ─────────────────────────────────────

    def _upload_firmware(self, request, action):
        """Upload firmware .bin cho trạm này (ghi đè file cũ)."""
        from django.contrib import messages
        from django.core.files.storage import default_storage

        fw_file = request.FILES.get("firmware_file")
        if not fw_file:
            messages.error(request, "Chưa chọn file firmware.")
            return

        # Validate extension
        if not fw_file.name.lower().endswith(".bin"):
            messages.error(request, "Chỉ chấp nhận file .bin")
            return

        # Validate size (max 16MB)
        if fw_file.size > 16 * 1024 * 1024:
            messages.error(request, "File firmware quá lớn (tối đa 16MB).")
            return

        s = self.station

        # Xóa file firmware cũ nếu có
        if s.firmware_file:
            old_path = s.firmware_file.path
            if default_storage.exists(old_path):
                default_storage.delete(old_path)

        # Ghi đè trực tiếp vào đường dẫn cố định firmware/{device_id}.bin
        # Không dùng Django storage để tránh bị đổi tên thành {device_id}_suffix.bin
        fw_dest_rel = f"firmware/{s.device_id}.bin"
        fw_dest_abs = os.path.join(settings.MEDIA_ROOT, fw_dest_rel)
        os.makedirs(os.path.dirname(fw_dest_abs), exist_ok=True)

        sha256 = hashlib.sha256()
        with open(fw_dest_abs, "wb") as dest:
            for chunk in fw_file.chunks():
                dest.write(chunk)
                sha256.update(chunk)
        checksum = sha256.hexdigest()

        s.firmware_file = fw_dest_rel
        s.firmware_checksum = checksum
        s.firmware_uploaded_at = timezone.now()
        s.save(update_fields=["firmware_file", "firmware_checksum", "firmware_uploaded_at"])

        messages.success(
            request,
            f"Đã upload firmware ({fw_file.size // 1024}KB, SHA256: {checksum[:12]}…)"
        )

    def _ota_update(self, request, action):
        """Gửi lệnh OTA update xuống device qua MQTT."""
        from django.contrib import messages
        from station.event_push import push_ota_log

        s = self.station

        if not s.firmware_file:
            messages.error(request, "Chưa upload firmware cho trạm này.")
            return

        # Build download URL
        fw_url = request.build_absolute_uri(s.firmware_file.url)

        cmd_payload = {
            "cmd": "ota_update",
            "url": fw_url,
            "checksum": s.firmware_checksum,
        }

        # Reset OTA state
        s.ota_status = "pending"
        s.ota_progress = 0
        s.ota_message = "Đang gửi lệnh OTA..."
        s.save(update_fields=["ota_status", "ota_progress", "ota_message"])

        # Push log to WebSocket console
        push_ota_log(
            s.pk,
            "Đang gửi lệnh OTA update...",
            ota_status="pending",
            ota_progress=0,
        )

        ok = send_cmd(s.device_id, cmd_payload)
        if ok:
            s.ota_status = "sent"
            s.ota_message = "Lệnh OTA đã gửi, chờ device phản hồi..."
            s.save(update_fields=["ota_status", "ota_message"])

            push_ota_log(
                s.pk,
                "Lệnh OTA đã gửi thành công. Chờ device tải firmware...",
                ota_status="sent",
                ota_progress=0,
            )
            messages.success(request, "Đã gửi lệnh OTA update.")
        else:
            s.ota_status = "failed"
            s.ota_message = "Không thể gửi lệnh OTA (MQTT broker lỗi)"
            s.save(update_fields=["ota_status", "ota_message"])

            push_ota_log(
                s.pk,
                "LỖI: Không thể gửi lệnh OTA. Kiểm tra MQTT broker.",
                ota_status="failed",
                ota_progress=0,
            )
            messages.error(request, "Không thể gửi lệnh OTA. Kiểm tra MQTT broker.")


class StationWorkbenchEmbedView(StationWorkbenchView):
    """Workbench dạng embed (không có sidebar/nav), dùng trong drawer iframe."""
    template_name = "station/workbench_embed.html"

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        # Cho phép load trong iframe cùng origin
        response['X-Frame-Options'] = 'SAMEORIGIN'
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        s = self.station
        # Override: chỉ lấy sensor đang active cho embed view
        ctx["analog_sensors"] = s.analog_channels.filter(is_active=True)
        ctx["encoder_sensors"] = s.encoder_channels.filter(is_active=True)
        ctx["rain_sensors"] = s.digital_inputs.filter(is_active=True)
        # Inactive channels cho modal "Thêm sensor"
        ctx["inactive_analog"] = s.analog_channels.filter(is_active=False)
        ctx["inactive_encoder"] = s.encoder_channels.filter(is_active=False)
        ctx["inactive_di"] = s.digital_inputs.filter(is_active=False)
        return ctx

    def post(self, request, *args, **kwargs):
        action = request.POST.get("action", "")
        if action == "activate_fixed":
            return self._handle_activate_fixed(request)
        if action == "save_fixed_embed":
            return self._handle_save_fixed_embed(request)
        if action == "deactivate_fixed":
            return self._handle_deactivate_fixed(request)
        # Tất cả action khác → delegate lên parent
        return super().post(request, *args, **kwargs)

    def _handle_deactivate_fixed(self, request):
        """Hủy kích hoạt 1 kênh cố định (AI/ED/DI), reset về mặc định."""
        from django.http import JsonResponse
        if not _can_write_sensor(request.user):
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": "Bạn không đủ quyền."}]})

        channel_type = request.POST.get("channel_type", "")
        channel_code = request.POST.get("channel_code", "").strip()

        qs_map = {
            "analog": self.station.analog_channels,
            "encoder": self.station.encoder_channels,
            "di": self.station.digital_inputs,
        }
        qs = qs_map.get(channel_type)
        if not qs or not channel_code:
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": "Loại kênh hoặc mã kênh không hợp lệ."}]})

        try:
            sensor = qs.get(channel_code=channel_code, is_active=True)
        except Exception:
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": f"Kênh {channel_code} không tìm thấy."}]})

        sensor.is_active = False
        sensor.display_name = ""
        sensor.unit = ""
        sensor.save()

        return JsonResponse({"ok": True, "messages": [{"level": "success", "text": f"Đã hủy kích hoạt kênh {channel_code}."}]})

    def _handle_activate_fixed(self, request):
        """Kích hoạt 1 kênh cố định (AI/ED/DI) chưa active."""
        from django.http import JsonResponse
        if not _can_write_sensor(request.user):
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": "Bạn không đủ quyền."}]})

        channel_type = request.POST.get("channel_type", "")
        channel_code = request.POST.get("channel_code", "").strip()
        display_name = request.POST.get("name", "").strip()
        unit = request.POST.get("unit", "").strip()

        qs_map = {
            "analog": self.station.analog_channels,
            "encoder": self.station.encoder_channels,
            "di": self.station.digital_inputs,
        }
        qs = qs_map.get(channel_type)
        if not qs or not channel_code:
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": "Loại kênh hoặc mã kênh không hợp lệ."}]})

        try:
            sensor = qs.get(channel_code=channel_code, is_active=False)
        except Exception:
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": f"Kênh {channel_code} không tồn tại hoặc đã active."}]})

        sensor.is_active = True
        sensor.display_name = display_name
        sensor.unit = unit
        sensor.save()

        try:
            push_station_config(self.station)
        except Exception as e:
            logger.warning("Push config MQTT lỗi: %s", e)

        return JsonResponse({"ok": True, "messages": [{"level": "success", "text": f"Đã kích hoạt kênh {channel_code}."}]})

    def _handle_save_fixed_embed(self, request):
        """Lưu toàn bộ kênh cố định (analog + encoder + DI) trong 1 request."""
        from django.http import JsonResponse
        if not _can_write_sensor(request.user):
            return JsonResponse({"ok": False, "messages": [{"level": "error", "text": "Bạn không đủ quyền."}]})

        for qs in [
            self.station.analog_channels.filter(is_active=True),
            self.station.encoder_channels.filter(is_active=True),
            self.station.digital_inputs.filter(is_active=True),
            self.station.rs485_bus1_sensors.all(),
            self.station.rs485_bus2_sensors.all(),
            self.station.modbus_tcp_sensors.all(),
            self.station.iec62056_sensors.all(),
        ]:
            for sensor in qs:
                sid = str(sensor.id)
                # Tên: fixed dùng display_name, dynamic dùng sensor_name
                name_val = request.POST.get(f"name_{sid}", "")
                if hasattr(sensor, "display_name"):
                    sensor.display_name = name_val if name_val else sensor.display_name
                elif hasattr(sensor, "sensor_name"):
                    sensor.sensor_name = name_val if name_val else sensor.sensor_name
                sensor.unit = request.POST.get(f"unit_{sid}", sensor.unit)
                sensor.calc_mode = request.POST.get(f"calc_mode_{sid}", sensor.calc_mode)
                sensor.weight = _safe_decimal(request.POST.get(f"weight_{sid}"))
                sensor.x1 = _safe_decimal(request.POST.get(f"x1_{sid}"))
                sensor.y1 = _safe_decimal(request.POST.get(f"y1_{sid}"))
                sensor.x2 = _safe_decimal(request.POST.get(f"x2_{sid}"))
                sensor.y2 = _safe_decimal(request.POST.get(f"y2_{sid}"))
                # Kết nối Modbus (RS485 / TCP)
                if hasattr(sensor, "slave_id") and request.POST.get(f"slave_id_{sid}"):
                    try:
                        sensor.slave_id = int(request.POST[f"slave_id_{sid}"])
                    except ValueError:
                        pass
                if hasattr(sensor, "register_address") and request.POST.get(f"reg_{sid}"):
                    try:
                        sensor.register_address = int(request.POST[f"reg_{sid}"])
                    except ValueError:
                        pass
                if hasattr(sensor, "poll_interval_sec") and request.POST.get(f"poll_{sid}"):
                    try:
                        sensor.poll_interval_sec = int(request.POST[f"poll_{sid}"])
                    except ValueError:
                        pass
                # Kết nối TCP
                if hasattr(sensor, "host") and request.POST.get(f"host_{sid}"):
                    sensor.host = request.POST[f"host_{sid}"].strip()
                if hasattr(sensor, "port") and request.POST.get(f"port_{sid}"):
                    try:
                        sensor.port = int(request.POST[f"port_{sid}"])
                    except ValueError:
                        pass
                # Kết nối IEC 62056
                if hasattr(sensor, "obis_code") and request.POST.get(f"obis_{sid}"):
                    sensor.obis_code = request.POST[f"obis_{sid}"].strip()
                if hasattr(sensor, "meter_address"):
                    sensor.meter_address = request.POST.get(f"meter_addr_{sid}", sensor.meter_address)
                if hasattr(sensor, "baudrate") and request.POST.get(f"baudrate_{sid}"):
                    try:
                        sensor.baudrate = int(request.POST[f"baudrate_{sid}"])
                    except ValueError:
                        pass
                sensor.save()

        # Xử lý virtual rows mới thêm từ modal (chưa có trong DB)
        self._process_new_sensors(request)

        try:
            push_station_config(self.station)
        except Exception as e:
            logger.warning("Push config MQTT lỗi: %s", e)

        return JsonResponse({"ok": True, "messages": [{"level": "success", "text": "Đã lưu cấu hình cảm biến."}]})

    # ── Xử lý virtual rows mới được thêm từ modal ──────────────────
    def _process_new_sensors(self, request):
        """Tạo mới các sensor được add từ modal (chưa có trong DB)."""
        station = self.station

        # Fixed channels (analog / encoder / di) — chỉ activate, không tạo mới
        for ftype in ("analog", "encoder", "di"):
            count = int(request.POST.get(f"new_{ftype}_count", 0) or 0)
            qs_map = {
                "analog": station.analog_channels,
                "encoder": station.encoder_channels,
                "di": station.digital_inputs,
            }
            qs = qs_map[ftype]
            for i in range(count):
                code = request.POST.get(f"new_{ftype}_{i}_code", "").strip()
                if not code:
                    continue
                name = request.POST.get(f"new_{ftype}_{i}_name", "").strip()
                unit = request.POST.get(f"new_{ftype}_{i}_unit", "").strip()
                calc = request.POST.get(f"new_{ftype}_{i}_calc_mode", "weight")
                try:
                    sensor = qs.get(channel_code=code)
                    if not sensor.is_active:
                        sensor.is_active = True
                        sensor.display_name = name
                        sensor.unit = unit
                        sensor.calc_mode = calc
                        sensor.weight = _safe_decimal(request.POST.get(f"new_{ftype}_{i}_weight"))
                        sensor.x1 = _safe_decimal(request.POST.get(f"new_{ftype}_{i}_x1"))
                        sensor.y1 = _safe_decimal(request.POST.get(f"new_{ftype}_{i}_y1"))
                        sensor.x2 = _safe_decimal(request.POST.get(f"new_{ftype}_{i}_x2"))
                        sensor.y2 = _safe_decimal(request.POST.get(f"new_{ftype}_{i}_y2"))
                        sensor.save()
                except Exception:
                    pass  # channel_code không tồn tại hoặc đã active

        # RS485 Bus 1 / Bus 2
        for bus_key, ModelClass, get_qs in (
            ("rs485_1", None, lambda: station.rs485_bus1_sensors),
            ("rs485_2", None, lambda: station.rs485_bus2_sensors),
        ):
            from station.models.sensor import RS485Bus1SensorConfig, RS485Bus2SensorConfig
            ModelClass = RS485Bus1SensorConfig if bus_key == "rs485_1" else RS485Bus2SensorConfig
            count = int(request.POST.get(f"new_{bus_key}_count", 0) or 0)
            for i in range(count):
                bus_val = request.POST.get(f"new_{bus_key}_{i}_bus", "").strip()
                if not bus_val:
                    continue
                name = request.POST.get(f"new_{bus_key}_{i}_name", f"Sensor {bus_val}").strip()
                unit = request.POST.get(f"new_{bus_key}_{i}_unit", "").strip()
                slave_id = int(request.POST.get(f"new_{bus_key}_{i}_slave", 1) or 1)
                reg = int(request.POST.get(f"new_{bus_key}_{i}_reg", 0) or 0)
                poll = int(request.POST.get(f"new_{bus_key}_{i}_poll", 5) or 5)
                calc = request.POST.get(f"new_{bus_key}_{i}_calc_mode", "weight")
                try:
                    sensor = ModelClass.objects.create(
                        station=station,
                        sensor_name=name or f"Sensor {bus_val}",
                        unit=unit,
                        slave_id=slave_id,
                        register_address=reg,
                        poll_interval_sec=poll,
                        calc_mode=calc,
                        weight=_safe_decimal(request.POST.get(f"new_{bus_key}_{i}_weight")),
                    )
                except Exception:
                    pass  # duplicate check failed

        # Modbus TCP
        from station.models.sensor import ModbusTcpSensorConfig
        count = int(request.POST.get("new_tcp_count", 0) or 0)
        for i in range(count):
            flag = request.POST.get(f"new_tcp_{i}_flag", "")
            if not flag:
                continue
            name = request.POST.get(f"new_tcp_{i}_name", "Sensor TCP").strip()
            unit = request.POST.get(f"new_tcp_{i}_unit", "").strip()
            host = request.POST.get(f"new_tcp_{i}_host", "0.0.0.0").strip() or "0.0.0.0"
            port = int(request.POST.get(f"new_tcp_{i}_port", 502) or 502)
            slave_id = int(request.POST.get(f"new_tcp_{i}_slave", 1) or 1)
            reg = int(request.POST.get(f"new_tcp_{i}_reg", 0) or 0)
            poll = int(request.POST.get(f"new_tcp_{i}_poll", 5) or 5)
            calc = request.POST.get(f"new_tcp_{i}_calc_mode", "weight")
            try:
                ModbusTcpSensorConfig.objects.create(
                    station=station,
                    sensor_name=name or "Sensor TCP",
                    unit=unit,
                    host=host,
                    port=port,
                    slave_id=slave_id,
                    register_address=reg,
                    poll_interval_sec=poll,
                    calc_mode=calc,
                    weight=_safe_decimal(request.POST.get(f"new_tcp_{i}_weight")),
                )
            except Exception:
                pass


class StationCmdView(LoginRequiredMixin, TemplateView):
    """
    POST /stations/<pk>/cmd/
    Gửi lệnh điều khiển xuống ESP qua topic station/{device_id}/cmd.

    Body JSON:
        {"cmd": "reset"}
        {"cmd": "set_wifi", "ssid": "...", "password": "..."}
        {"cmd": "set_mqtt", "host": "...", "port": 1883}
    """
    login_url = reverse_lazy("login")

    def post(self, request, pk):
        station = get_object_or_404(Station, pk=pk)

        try:
            body = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({"ok": False, "error": "JSON không hợp lệ"}, status=400)

        cmd = body.get("cmd")
        VALID_CMDS = {"reset", "set_wifi", "set_mqtt"}
        if cmd not in VALID_CMDS:
            return JsonResponse({"ok": False, "error": f"cmd không hợp lệ: {cmd}"}, status=400)

        # Validate theo từng loại lệnh
        if cmd == "set_wifi":
            if not body.get("ssid"):
                return JsonResponse({"ok": False, "error": "Thiếu ssid"}, status=400)
        elif cmd == "set_mqtt":
            if not body.get("host"):
                return JsonResponse({"ok": False, "error": "Thiếu host"}, status=400)

        ok = send_cmd(station.device_id, body)
        if ok:
            return JsonResponse({"ok": True, "cmd": cmd})
        return JsonResponse({"ok": False, "error": "Publish thất bại, kiểm tra MQTT broker"}, status=500)
