from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views import View
from django.views.generic import ListView

from ..models import CalculatedValue, StationSensor
from ..models.alert_rule import AlertRule


def _can_write(user):
    if user.is_superuser:
        return True
    profile = getattr(user, "profile", None)
    if not profile:
        return False
    from ..models import Profile
    return profile.has_role(Profile.ROLE_ENGINEER)


class AlertRuleListView(LoginRequiredMixin, ListView):
    model = AlertRule
    template_name = "alert_rule/list.html"
    context_object_name = "rules"
    login_url = reverse_lazy("login")

    def get_queryset(self):
        return (
            AlertRule.objects
            .select_related("source_sensor__station", "source_calculated")
            .order_by("name")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["segment"] = "alert-rules"
        ctx["condition_choices"] = AlertRule.CONDITION_CHOICES
        ctx["level_choices"] = AlertRule.LEVEL_CHOICES
        ctx["can_write"] = _can_write(self.request.user)
        return ctx


@method_decorator(login_required, name="dispatch")
class AlertRuleCreateView(View):
    def post(self, request):
        if not _can_write(request.user):
            return JsonResponse({"error": "Không đủ quyền"}, status=403)

        source_type = request.POST.get("source_type", "")
        if source_type not in (AlertRule.SOURCE_SENSOR, AlertRule.SOURCE_CALC):
            return JsonResponse({"error": "Loại nguồn không hợp lệ"}, status=400)

        source_sensor = None
        source_calculated = None
        if source_type == AlertRule.SOURCE_SENSOR:
            sensor_id = request.POST.get("source_sensor_id", "").strip()
            if not sensor_id:
                return JsonResponse({"error": "Chưa chọn sensor"}, status=400)
            source_sensor = get_object_or_404(StationSensor, pk=sensor_id)
        else:
            cv_id = request.POST.get("source_calculated_id", "").strip()
            if not cv_id:
                return JsonResponse({"error": "Chưa chọn giá trị tính toán"}, status=400)
            source_calculated = get_object_or_404(CalculatedValue, pk=cv_id)

        condition = request.POST.get("condition", "")
        if condition not in dict(AlertRule.CONDITION_CHOICES):
            return JsonResponse({"error": "Điều kiện không hợp lệ"}, status=400)

        threshold_raw = request.POST.get("threshold", "").strip()
        try:
            float(threshold_raw)
        except (ValueError, TypeError):
            return JsonResponse({"error": "Giá trị ngưỡng không hợp lệ"}, status=400)

        level = request.POST.get("level", AlertRule.LEVEL_WARNING)
        if level not in dict(AlertRule.LEVEL_CHOICES):
            level = AlertRule.LEVEL_WARNING

        cooldown = request.POST.get("cooldown_minutes", "5").strip()
        try:
            cooldown = max(1, int(cooldown))
        except (ValueError, TypeError):
            cooldown = 5

        rule = AlertRule.objects.create(
            name=request.POST.get("name", "").strip(),
            source_type=source_type,
            source_sensor=source_sensor,
            source_calculated=source_calculated,
            condition=condition,
            threshold=threshold_raw,
            level=level,
            message=request.POST.get("message", "").strip(),
            cooldown_minutes=cooldown,
            trigger_mode=request.POST.get("trigger_mode", AlertRule.TRIGGER_LEVEL),
            notify_recovery=request.POST.get("notify_recovery") == "on",
            is_active=request.POST.get("is_active") == "true",
            created_by=request.user,
        )
        return JsonResponse({"ok": True, "id": rule.pk, "name": str(rule)})


@method_decorator(login_required, name="dispatch")
class AlertRuleUpdateView(View):
    def post(self, request, pk):
        if not _can_write(request.user):
            return JsonResponse({"error": "Không đủ quyền"}, status=403)

        rule = get_object_or_404(AlertRule, pk=pk)

        source_type = request.POST.get("source_type", rule.source_type)
        if source_type not in (AlertRule.SOURCE_SENSOR, AlertRule.SOURCE_CALC):
            return JsonResponse({"error": "Loại nguồn không hợp lệ"}, status=400)

        source_sensor = None
        source_calculated = None
        if source_type == AlertRule.SOURCE_SENSOR:
            sensor_id = request.POST.get("source_sensor_id", "").strip()
            if not sensor_id:
                return JsonResponse({"error": "Chưa chọn sensor"}, status=400)
            source_sensor = get_object_or_404(StationSensor, pk=sensor_id)
        else:
            cv_id = request.POST.get("source_calculated_id", "").strip()
            if not cv_id:
                return JsonResponse({"error": "Chưa chọn giá trị tính toán"}, status=400)
            source_calculated = get_object_or_404(CalculatedValue, pk=cv_id)

        condition = request.POST.get("condition", rule.condition)
        if condition not in dict(AlertRule.CONDITION_CHOICES):
            return JsonResponse({"error": "Điều kiện không hợp lệ"}, status=400)

        threshold_raw = request.POST.get("threshold", str(rule.threshold)).strip()
        try:
            float(threshold_raw)
        except (ValueError, TypeError):
            return JsonResponse({"error": "Giá trị ngưỡng không hợp lệ"}, status=400)

        level = request.POST.get("level", rule.level)
        if level not in dict(AlertRule.LEVEL_CHOICES):
            level = rule.level

        cooldown = request.POST.get("cooldown_minutes", str(rule.cooldown_minutes)).strip()
        try:
            cooldown = max(1, int(cooldown))
        except (ValueError, TypeError):
            cooldown = rule.cooldown_minutes

        rule.name = request.POST.get("name", rule.name).strip()
        rule.source_type = source_type
        rule.source_sensor = source_sensor
        rule.source_calculated = source_calculated
        rule.condition = condition
        rule.threshold = threshold_raw
        rule.level = level
        rule.message = request.POST.get("message", rule.message).strip()
        rule.cooldown_minutes = cooldown
        rule.trigger_mode = request.POST.get("trigger_mode", rule.trigger_mode)
        rule.notify_recovery = request.POST.get("notify_recovery") == "on"
        rule.is_active = request.POST.get("is_active") == "true"
        rule.save()
        return JsonResponse({"ok": True})


@method_decorator(login_required, name="dispatch")
class AlertRuleDeleteView(View):
    def post(self, request, pk):
        if not _can_write(request.user):
            return JsonResponse({"error": "Không đủ quyền"}, status=403)
        rule = get_object_or_404(AlertRule, pk=pk)
        rule.delete()
        return JsonResponse({"ok": True})


@method_decorator(login_required, name="dispatch")
class AlertRuleSourceSearchView(View):
    """
    API tìm kiếm nguồn dữ liệu cho modal.
    GET /api/alert-rules/source-search/?type=sensor&q=Z
    GET /api/alert-rules/source-search/?type=calc&q=Q
    Trả về tối đa 20 kết quả.
    """
    def get(self, request):
        source_type = request.GET.get("type", "")
        q = request.GET.get("q", "").strip()

        if source_type == AlertRule.SOURCE_SENSOR:
            qs = StationSensor.objects.select_related("station").order_by(
                "station__name", "sensor_code"
            )
            if q:
                qs = qs.filter(
                    sensor_code__icontains=q
                ) | qs.filter(
                    name__icontains=q
                ) | qs.filter(
                    station__name__icontains=q
                )
            results = [
                {
                    "id": s.pk,
                    "type": AlertRule.SOURCE_SENSOR,
                    "label": f"{s.sensor_code} — {s.name}",
                    "sub": s.station.name if s.station else "",
                }
                for s in qs[:20]
            ]

        elif source_type == AlertRule.SOURCE_CALC:
            qs = CalculatedValue.objects.filter(is_active=True).order_by("code")
            if q:
                qs = qs.filter(code__icontains=q) | qs.filter(name__icontains=q)
            results = [
                {
                    "id": cv.pk,
                    "type": AlertRule.SOURCE_CALC,
                    "label": f"{cv.code} — {cv.name}",
                    "sub": cv.unit,
                }
                for cv in qs[:20]
            ]

        else:
            # type=all: trả về cả sensor lẫn giá trị tính toán
            sensor_qs = StationSensor.objects.select_related("station").order_by(
                "station__name", "sensor_code"
            )
            calc_qs = CalculatedValue.objects.filter(is_active=True).order_by("code")
            if q:
                sensor_qs = (
                    sensor_qs.filter(sensor_code__icontains=q)
                    | sensor_qs.filter(name__icontains=q)
                    | sensor_qs.filter(station__name__icontains=q)
                )
                calc_qs = calc_qs.filter(code__icontains=q) | calc_qs.filter(name__icontains=q)
            sensor_results = [
                {
                    "id": s.pk,
                    "type": AlertRule.SOURCE_SENSOR,
                    "label": f"{s.sensor_code} — {s.name}",
                    "sub": s.station.name if s.station else "",
                }
                for s in sensor_qs[:10]
            ]
            calc_results = [
                {
                    "id": cv.pk,
                    "type": AlertRule.SOURCE_CALC,
                    "label": f"{cv.code} — {cv.name}",
                    "sub": cv.unit,
                }
                for cv in calc_qs[:10]
            ]
            results = sensor_results + calc_results

        return JsonResponse({"results": results})
