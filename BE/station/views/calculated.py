from collections import OrderedDict
import re

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView

from ..models import (
    CalculatedValue,
    InterpolationTable,
    Profile,
    Station,
    StationSensor,
)
from ..models.sensor import (
    AnalogChannelConfig,
    EncoderChannelConfig,
    DigitalInputConfig,
    RS485Bus1SensorConfig,
    RS485Bus2SensorConfig,
    ModbusTcpSensorConfig,
    IEC62056SensorConfig,
)


def _can_write_calculated(user):
    if user.is_superuser:
        return True
    profile = getattr(user, "profile", None)
    if not profile:
        return False
    return profile.has_role(Profile.ROLE_ENGINEER)


class CalculatedValueListView(LoginRequiredMixin, ListView):
    model = CalculatedValue
    template_name = "calculated/list.html"
    context_object_name = "calculated_values"
    login_url = reverse_lazy("login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["segment"] = "calculated-values"

        # Group by display_group
        groups = OrderedDict()
        for cv in context["calculated_values"]:
            group_name = cv.display_group or "Khác"
            groups.setdefault(group_name, []).append(cv)
        context["groups"] = groups

        context["stations"] = Station.objects.all()
        context["tables"] = InterpolationTable.objects.filter(is_active=True)
        return context

    def post(self, request, *args, **kwargs):
        if not _can_write_calculated(request.user):
            messages.error(request, "Bạn không đủ quyền để cấu hình.")
            return redirect(reverse_lazy("calculated-values"))

        action = request.POST.get("action")
        if action != "update":
            return redirect(reverse_lazy("calculated-values"))

        calc_id = request.POST.get("calc_id")
        cv = get_object_or_404(CalculatedValue, pk=calc_id)

        source_sensor_id = request.POST.get("source_sensor") or None
        secondary_sensor_id = request.POST.get("secondary_sensor") or None
        table_id = request.POST.get("interpolation_table") or None
        source_calculated_id = request.POST.get("source_calculated") or None
        secondary_calculated_id = request.POST.get("secondary_calculated") or None
        formula = request.POST.get("formula", "").strip()
        new_name = request.POST.get("cv_name", "").strip()

        cv.source_sensor_id = source_sensor_id
        cv.secondary_sensor_id = secondary_sensor_id
        cv.interpolation_table_id = table_id
        cv.source_calculated_id = source_calculated_id
        cv.secondary_calculated_id = secondary_calculated_id
        cv.formula = formula
        if new_name:
            cv.name = new_name
        update_fields = [
            "source_sensor_id", "secondary_sensor_id", "interpolation_table_id",
            "source_calculated_id", "secondary_calculated_id", "formula", "updated_at",
        ]
        if new_name:
            update_fields.append("name")
        cv.save(update_fields=update_fields)

        messages.success(request, f"Đã cập nhật cấu hình cho {cv.name}.")
        return redirect(reverse_lazy("calculated-values"))


# ── Nhóm tổ phát ────────────────────────────────────────────────────
TURBINE_GROUP = "LƯU LƯỢNG QUA NHÀ MÁY"
TURBINE_CODE_PREFIX = "Q_H"  # Q_H1, Q_H2, Q_H3 ...
Q_PHAT_CODE = "Q_phat"


class AddTurbineUnitView(LoginRequiredMixin, View):
    """Thêm tổ phát mới (Q_Hn) và cập nhật Q_phat sang method sum."""
    login_url = reverse_lazy("login")

    def post(self, request, *args, **kwargs):
        if not _can_write_calculated(request.user):
            messages.error(request, "Bạn không đủ quyền thực hiện.")
            return redirect(reverse_lazy("calculated-values"))

        turbine_name = request.POST.get("turbine_name", "").strip()
        if not turbine_name:
            messages.error(request, "Tên tổ máy không được để trống.")
            return redirect(reverse_lazy("calculated-values"))

        # Tìm tất cả Q_Hn hiện có để xác định n tiếp theo
        existing = CalculatedValue.objects.filter(
            code__regex=r'^Q_H\d+$',
            display_group=TURBINE_GROUP,
        ).values_list("code", flat=True)

        nums = []
        for code in existing:
            m = re.match(r'^Q_H(\d+)$', code)
            if m:
                nums.append(int(m.group(1)))
        next_n = max(nums) + 1 if nums else 1

        new_code = f"{TURBINE_CODE_PREFIX}{next_n}"

        if CalculatedValue.objects.filter(code=new_code).exists():
            messages.error(request, f"Mã {new_code} đã tồn tại.")
            return redirect(reverse_lazy("calculated-values"))

        # Tạo CalculatedValue mới
        source_sensor_id = request.POST.get("source_sensor") or None
        table_id = request.POST.get("interpolation_table") or None

        CalculatedValue.objects.create(
            code=new_code,
            name=turbine_name,
            unit="m³/s",
            calc_method="interpolation",
            display_group=TURBINE_GROUP,
            display_order=next_n,
            color="info",
            is_active=True,
            is_turbine=True,
            source_sensor_id=source_sensor_id,
            interpolation_table_id=table_id,
        )

        # Cập nhật Q_phat → sum tất cả Q_H*
        all_codes = sorted(
            CalculatedValue.objects.filter(
                code__regex=r'^Q_H\d+$',
                display_group=TURBINE_GROUP,
                is_active=True,
            ).values_list("code", flat=True),
            key=lambda c: int(re.search(r'\d+', c).group()),
        )
        formula_str = ",".join(all_codes)

        try:
            q_phat = CalculatedValue.objects.get(code=Q_PHAT_CODE)
            q_phat.calc_method = "sum"
            q_phat.formula = formula_str
            q_phat.source_calculated_id = None
            q_phat.secondary_calculated_id = None
            q_phat.save(update_fields=["calc_method", "formula", "source_calculated_id", "secondary_calculated_id", "updated_at"])
        except CalculatedValue.DoesNotExist:
            pass

        messages.success(request, f"Đã thêm tổ máy {new_code} — {turbine_name}. Q_phat cập nhật: {formula_str}.")
        return redirect(reverse_lazy("calculated-values"))


class DeleteTurbineUnitView(LoginRequiredMixin, View):
    """Xóa một tổ phát Q_Hn và cập nhật lại formula của Q_phat."""
    login_url = reverse_lazy("login")

    def post(self, request, pk, *args, **kwargs):
        if not _can_write_calculated(request.user):
            messages.error(request, "Bạn không đủ quyền thực hiện.")
            return redirect(reverse_lazy("calculated-values"))

        cv = get_object_or_404(CalculatedValue, pk=pk, display_group=TURBINE_GROUP)

        if not re.match(r'^Q_H\d+$', cv.code):
            messages.error(request, f"Không thể xóa CV '{cv.code}'. Chỉ xóa được tổ phát Q_Hn.")
            return redirect(reverse_lazy("calculated-values"))

        deleted_code = cv.code

        with transaction.atomic():
            cv.delete()
            remaining = sorted(
                CalculatedValue.objects.filter(
                    code__regex=r'^Q_H\d+$',
                    display_group=TURBINE_GROUP,
                    is_active=True,
                ).values_list("code", flat=True),
                key=lambda c: int(re.search(r'\d+', c).group()),
            )
            formula_str = ",".join(remaining)
            try:
                q_phat = CalculatedValue.objects.get(code=Q_PHAT_CODE)
                q_phat.formula = formula_str
                q_phat.save(update_fields=["formula", "updated_at"])
            except CalculatedValue.DoesNotExist:
                pass

        messages.success(request, f"Đã xóa tổ máy {deleted_code}. Q_phat cập nhật: {formula_str or '(trống)'}.")
        return redirect(reverse_lazy("calculated-values"))


# ── Nhóm mưa lưu vực 24h ────────────────────────────────────────────
RAIN_GROUP = "MƯA LƯU VỰC 24H"
RAIN_CODE_PREFIX = "Mua_"   # Mua_1, Mua_2 ...
RAIN_TOTAL_CODE = "Mua_tong"
RAIN_CV_CODE    = "Mua_cv"  # rainfall_avg — trung bình N trạm 15 phút


class AddRainStationView(LoginRequiredMixin, View):
    """Thêm trạm mưa mới (Mua_n) và cập nhật Mua_tong sang method sum."""
    login_url = reverse_lazy("login")

    def post(self, request, *args, **kwargs):
        if not _can_write_calculated(request.user):
            messages.error(request, "Bạn không đủ quyền thực hiện.")
            return redirect(reverse_lazy("calculated-values"))

        rain_name = request.POST.get("rain_name", "").strip()
        if not rain_name:
            messages.error(request, "Tên trạm mưa không được để trống.")
            return redirect(reverse_lazy("calculated-values"))

        existing = CalculatedValue.objects.filter(
            code__regex=r'^Mua_\d+$',
            display_group=RAIN_GROUP,
        ).values_list("code", flat=True)

        nums = []
        for code in existing:
            m = re.match(r'^Mua_(\d+)$', code)
            if m:
                nums.append(int(m.group(1)))
        next_n = max(nums) + 1 if nums else 1

        new_code = f"{RAIN_CODE_PREFIX}{next_n}"

        if CalculatedValue.objects.filter(code=new_code).exists():
            messages.error(request, f"Mã {new_code} đã tồn tại.")
            return redirect(reverse_lazy("calculated-values"))

        source_sensor_id = request.POST.get("source_sensor") or None

        with transaction.atomic():
            CalculatedValue.objects.create(
                code=new_code,
                name=rain_name,
                unit="mm",
                calc_method="direct",
                display_group=RAIN_GROUP,
                display_order=next_n,
                color="primary",
                is_active=True,
                source_sensor_id=source_sensor_id,
            )

            all_codes = sorted(
                CalculatedValue.objects.filter(
                    code__regex=r'^Mua_\d+$',
                    display_group=RAIN_GROUP,
                    is_active=True,
                ).values_list("code", flat=True),
                key=lambda c: int(re.search(r'\d+', c).group()),
            )
            formula_str = ",".join(all_codes)

            mua_tong, created = CalculatedValue.objects.get_or_create(
                code=RAIN_TOTAL_CODE,
                defaults=dict(
                    name="Mưa lưu vực",
                    unit="mm",
                    calc_method="sum",
                    display_group=RAIN_GROUP,
                    display_order=0,
                    color="info",
                    is_active=True,
                    formula=formula_str,
                ),
            )
            if not created:
                mua_tong.calc_method = "sum"
                mua_tong.formula = formula_str
                mua_tong.save(update_fields=["calc_method", "formula", "updated_at"])

            # Đồng bộ Mua_cv (rainfall_avg) — cùng danh sách trạm
            try:
                mua_cv = CalculatedValue.objects.get(code=RAIN_CV_CODE)
                mua_cv.formula = formula_str
                mua_cv.save(update_fields=["formula", "updated_at"])
            except CalculatedValue.DoesNotExist:
                CalculatedValue.objects.create(
                    code=RAIN_CV_CODE,
                    name="Mưa lưu vực",
                    unit="mm",
                    calc_method="rainfall_avg",
                    display_group=RAIN_GROUP,
                    display_order=11,
                    color="primary",
                    is_active=True,
                    formula=formula_str,
                )

        messages.success(request, f"Đã thêm trạm mưa {new_code} — {rain_name}.")
        return redirect(reverse_lazy("calculated-values"))


class DeleteRainStationView(LoginRequiredMixin, View):
    """Xóa một trạm mưa Mua_n và cập nhật lại formula của Mua_tong."""
    login_url = reverse_lazy("login")

    def post(self, request, pk, *args, **kwargs):
        if not _can_write_calculated(request.user):
            messages.error(request, "Bạn không đủ quyền thực hiện.")
            return redirect(reverse_lazy("calculated-values"))

        cv = get_object_or_404(CalculatedValue, pk=pk, display_group=RAIN_GROUP)

        if not re.match(r'^Mua_\d+$', cv.code):
            messages.error(request, f"Không thể xóa CV '{cv.code}'. Chỉ xóa được trạm mưa Mua_n.")
            return redirect(reverse_lazy("calculated-values"))

        deleted_code = cv.code

        with transaction.atomic():
            cv.delete()
            remaining = sorted(
                CalculatedValue.objects.filter(
                    code__regex=r'^Mua_\d+$',
                    display_group=RAIN_GROUP,
                    is_active=True,
                ).values_list("code", flat=True),
                key=lambda c: int(re.search(r'\d+', c).group()),
            )
            formula_str = ",".join(remaining)
            try:
                mua_tong = CalculatedValue.objects.get(code=RAIN_TOTAL_CODE)
                mua_tong.formula = formula_str
                mua_tong.save(update_fields=["formula", "updated_at"])
            except CalculatedValue.DoesNotExist:
                pass

            # Đồng bộ Mua_cv (rainfall_avg) — cùng danh sách trạm còn lại
            try:
                mua_cv = CalculatedValue.objects.get(code=RAIN_CV_CODE)
                mua_cv.formula = formula_str
                mua_cv.save(update_fields=["formula", "updated_at"])
            except CalculatedValue.DoesNotExist:
                pass

        messages.success(request, f"Đã xóa trạm mưa {deleted_code}. Mua_tong cập nhật: {formula_str or '(trống)'}.")
        return redirect(reverse_lazy("calculated-values"))


class StationSensorApiView(LoginRequiredMixin, View):
    """API trả danh sách sensor active của 1 trạm, nhóm theo loại kênh."""
    login_url = reverse_lazy("login")

    # (model, channel_type, group_label, code_field, name_field)
    SENSOR_SOURCES = [
        (AnalogChannelConfig, "analog", "Analog", "channel_code", "display_name"),
        (EncoderChannelConfig, "encoder", "Encoder", "channel_code", "display_name"),
        (DigitalInputConfig, "di", "Digital Input", "channel_code", "display_name"),
        (RS485Bus1SensorConfig, "rs485_1", "RS485 Bus 1", "channel_code", "sensor_name"),
        (RS485Bus2SensorConfig, "rs485_2", "RS485 Bus 2", "channel_code", "sensor_name"),
        (ModbusTcpSensorConfig, "tcp", "Modbus TCP", "channel_code", "sensor_name"),
        (IEC62056SensorConfig, "iec62056", "IEC 62056", "channel_code", "sensor_name"),
    ]

    def get(self, request, station_id):
        groups = []

        for model, ch_type, group_label, code_field, name_field in self.SENSOR_SOURCES:
            qs = model.objects.filter(station_id=station_id, is_active=True)
            sensors = []
            for cfg in qs:
                code_val = str(getattr(cfg, code_field))
                name_val = getattr(cfg, name_field) or code_val

                ss, _ = StationSensor.objects.update_or_create(
                    station_id=station_id,
                    channel_type=ch_type,
                    channel_code=code_val,
                    defaults={
                        "sensor_code": code_val,
                        "name": name_val,
                        "unit": cfg.unit or "",
                    },
                )

                sensors.append({
                    "id": ss.id,
                    "code": ss.sensor_code,
                    "name": ss.name,
                    "unit": ss.unit,
                })

            if sensors:
                sensors.sort(key=lambda s: s["code"])
                groups.append({"label": group_label, "sensors": sensors})

        return JsonResponse({"groups": groups})


class StationLatestDataApiView(LoginRequiredMixin, View):
    """API trả dữ liệu sensor mới nhất của 1 trạm (từ SensorReading + StationSensor active)."""
    login_url = reverse_lazy("login")

    def get(self, request, station_id):
        station = get_object_or_404(Station, id=station_id, is_active=True)
        from django.utils import timezone as dj_tz
        from ..models.sensor import (
            AnalogChannelConfig, EncoderChannelConfig, DigitalInputConfig,
            RS485Bus1SensorConfig, RS485Bus2SensorConfig,
            ModbusTcpSensorConfig, IEC62056SensorConfig,
        )

        # Tập hợp (channel_type, channel_code) của các kênh đang active
        ACTIVE_SOURCES = [
            (AnalogChannelConfig,    "analog"),
            (EncoderChannelConfig,   "encoder"),
            (DigitalInputConfig,     "di"),
            (RS485Bus1SensorConfig,  "rs485_1"),
            (RS485Bus2SensorConfig,  "rs485_2"),
            (ModbusTcpSensorConfig,  "tcp"),
            (IEC62056SensorConfig,   "iec62056"),
        ]
        active_keys = set()
        for model, ch_type in ACTIVE_SOURCES:
            codes = model.objects.filter(station=station, is_active=True).values_list("channel_code", flat=True)
            for code in codes:
                active_keys.add((ch_type, str(code)))

        sensors = StationSensor.objects.filter(
            station=station,
            last_real_value__isnull=False,
        ).order_by("sensor_code")

        items = []
        last_ts = None
        for ss in sensors:
            if (ss.channel_type, ss.channel_code) not in active_keys:
                continue
            if ss.last_measured_at and (last_ts is None or ss.last_measured_at > last_ts):
                last_ts = ss.last_measured_at
            sensor_ts = ""
            if ss.last_measured_at:
                sensor_ts = dj_tz.localtime(ss.last_measured_at).strftime("%H:%M:%S %d/%m")
            items.append({
                "name": ss.name or ss.sensor_code,
                "code": ss.sensor_code,
                "unit": ss.unit or "",
                "value": float(ss.last_real_value),
                "raw": float(ss.last_raw_value) if ss.last_raw_value is not None else None,
                "ts": sensor_ts,
            })

        last_ts_str = ""
        if last_ts:
            local_ts = dj_tz.localtime(last_ts)
            last_ts_str = local_ts.strftime("%H:%M %d/%m/%Y")

        return JsonResponse({
            "station_id": station_id,
            "last_ts": last_ts_str,
            "values": items,
        })
