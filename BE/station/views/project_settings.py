import logging
import uuid

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.sites.models import Site
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import TemplateView

from ..models import Profile, Station
from ..models.site_settings import SiteProfile

logger = logging.getLogger(__name__)

ENGINE_TASK_NAME = "run-calculation-engine"
ENGINE_TASK_PATH = "station.tasks.run_calculation_engine"


def _sync_engine_schedule(interval_minutes: int):
    """
    Đồng bộ PeriodicTask cho engine tính toán với calc_interval_minutes.
    Tạo mới nếu chưa tồn tại. Celery Beat tự pick up thay đổi ngay lập tức
    vì dùng DatabaseScheduler.
    """
    try:
        from django_celery_beat.models import CrontabSchedule, PeriodicTask
        import json

        cron, _ = CrontabSchedule.objects.get_or_create(
            minute=f"*/{interval_minutes}",
            hour="*",
            day_of_week="*",
            day_of_month="*",
            month_of_year="*",
            timezone="Asia/Ho_Chi_Minh",
        )

        task, created = PeriodicTask.objects.update_or_create(
            name=ENGINE_TASK_NAME,
            defaults={
                "task": ENGINE_TASK_PATH,
                "crontab": cron,
                "interval": None,
                "solar": None,
                "clocked": None,
                "enabled": True,
                "kwargs": json.dumps({}),
            },
        )
        action = "Tạo mới" if created else "Cập nhật"
        logger.info(
            "[ProjectSettings] %s PeriodicTask '%s' → mỗi %d phút",
            action, ENGINE_TASK_NAME, interval_minutes,
        )
    except Exception as exc:  # noqa: BLE001
        logger.error(
            "[ProjectSettings] Không thể cập nhật PeriodicTask: %s", exc, exc_info=True
        )


def _can_write(user):
    if user.is_superuser:
        return True
    profile = getattr(user, "profile", None)
    return profile and profile.has_role(Profile.ROLE_ENGINEER)


AUTO_RESET_TASK_NAME = "auto-reset-stations"
AUTO_RESET_TASK_PATH = "station.tasks.auto_reset_stations"


def _sync_auto_reset_schedule(interval_minutes: int, enabled: bool):
    """
    Tạo / cập nhật / tắt PeriodicTask cho auto-reset-stations.
    enabled=False → task bị disabled (không xóa, để dữ liệu không mất).
    """
    try:
        from django_celery_beat.models import CrontabSchedule, PeriodicTask
        import json

        if interval_minutes <= 60:
            # Dùng crontab minute='*/N'
            cron, _ = CrontabSchedule.objects.get_or_create(
                minute=f"*/{interval_minutes}",
                hour="*",
                day_of_week="*",
                day_of_month="*",
                month_of_year="*",
                timezone="Asia/Ho_Chi_Minh",
            )
        else:
            # Đổi ra giờ nguyên (2h, 3h … 6h)
            hours = interval_minutes // 60
            cron, _ = CrontabSchedule.objects.get_or_create(
                minute="0",
                hour=f"*/{hours}",
                day_of_week="*",
                day_of_month="*",
                month_of_year="*",
                timezone="Asia/Ho_Chi_Minh",
            )

        PeriodicTask.objects.update_or_create(
            name=AUTO_RESET_TASK_NAME,
            defaults={
                "task": AUTO_RESET_TASK_PATH,
                "crontab": cron,
                "interval": None,
                "solar": None,
                "clocked": None,
                "enabled": enabled,
                "kwargs": json.dumps({}),
            },
        )
        logger.info(
            "[ProjectSettings] AutoReset PeriodicTask → %d phút, enabled=%s",
            interval_minutes, enabled,
        )
    except Exception as exc:
        logger.error("[ProjectSettings] Không thể cập nhật AutoReset PeriodicTask: %s", exc, exc_info=True)


def _get_or_create_profile():
    from django.conf import settings as django_settings
    site = Site.objects.get(pk=django_settings.SITE_ID)
    profile, _ = SiteProfile.objects.get_or_create(site=site)
    return profile


class ProjectSettingsView(LoginRequiredMixin, TemplateView):
    template_name = "settings/project.html"
    login_url = reverse_lazy("login")

    def get_context_data(self, **kwargs):
        from datetime import date
        from station.models.rainfall_reset import RainfallResetLog

        context = super().get_context_data(**kwargs)
        context["segment"] = "project-settings"
        context["profile"] = _get_or_create_profile()
        context["delta_t_choices"] = SiteProfile.DELTA_T_CHOICES
        context["negative_flow_choices"] = SiteProfile.NEGATIVE_FLOW_CHOICES
        context["calc_interval_choices"] = SiteProfile.CALC_INTERVAL_CHOICES
        context["auto_reset_interval_choices"] = SiteProfile.AUTO_RESET_INTERVAL_CHOICES
        context["all_stations"] = Station.objects.order_by("name")
        context["rainfall_station_ids"] = set(
            context["profile"].rainfall_stations.values_list("id", flat=True)
        )
        context["auto_reset_station_ids"] = set(
            context["profile"].auto_reset_stations.values_list("id", flat=True)
        )
        # Lần reset cuối mỗi trạm (auto hoặc manual) — tương thích SQLite
        from station.models.auto_reset_log import AutoResetLog
        ar_last_sent = {}
        for log in (
            AutoResetLog.objects
            .filter(station_id__in=context["auto_reset_station_ids"])
            .order_by("-sent_at")
        ):
            ar_last_sent.setdefault(log.station_id, log)
        context["auto_reset_last_sent"] = ar_last_sent
        # Log reset hôm nay
        today_logs = {
            log.station_id: log
            for log in RainfallResetLog.objects.filter(
                reset_date=date.today(),
                station_id__in=context["rainfall_station_ids"],
            ).select_related("station")
        }
        context["rainfall_reset_rows"] = [
            {"station": st, "log": today_logs.get(st.id)}
            for st in context["all_stations"]
            if st.id in context["rainfall_station_ids"]
        ]
        return context

    def post(self, request, *args, **kwargs):
        if not _can_write(request.user):
            messages.error(request, "Bạn không đủ quyền để thay đổi cài đặt dự án.")
            return redirect(reverse_lazy("project-settings"))

        profile = _get_or_create_profile()

        delta_t = request.POST.get("delta_t_seconds")
        if delta_t and delta_t.isdigit():
            profile.delta_t_seconds = int(delta_t)

        moving_avg = request.POST.get("moving_avg_points")
        if moving_avg and moving_avg.isdigit() and int(moving_avg) >= 1:
            profile.moving_avg_points = int(moving_avg)

        negative_flow = request.POST.get("negative_flow_handling")
        valid = [k for k, _ in SiteProfile.NEGATIVE_FLOW_CHOICES]
        if negative_flow in valid:
            profile.negative_flow_handling = negative_flow

        calc_interval = request.POST.get("calc_interval_minutes")
        valid_intervals = [k for k, _ in SiteProfile.CALC_INTERVAL_CHOICES]
        if calc_interval and calc_interval.isdigit() and int(calc_interval) in valid_intervals:
            profile.calc_interval_minutes = int(calc_interval)

        profile.save(update_fields=["delta_t_seconds", "moving_avg_points", "negative_flow_handling", "calc_interval_minutes"])

        # Đồng bộ Celery Beat schedule theo calc_interval_minutes mới
        _sync_engine_schedule(profile.calc_interval_minutes)

        # Lưu M2M rainfall_stations (phải sau profile.save())
        selected_ids = request.POST.getlist("rainfall_stations")
        try:
            selected_ids = [int(i) for i in selected_ids if str(i).isdigit()]
        except (ValueError, TypeError):
            selected_ids = []
        profile.rainfall_stations.set(
            Station.objects.filter(id__in=selected_ids)
        )

        # Lưu M2M auto_reset_stations + chu kỳ
        ar_ids = request.POST.getlist("auto_reset_stations")
        try:
            ar_ids = [int(i) for i in ar_ids if str(i).isdigit()]
        except (ValueError, TypeError):
            ar_ids = []
        profile.auto_reset_stations.set(
            Station.objects.filter(id__in=ar_ids)
        )

        ar_interval_raw = request.POST.get("auto_reset_interval_minutes", "60")
        valid_ar = [k for k, _ in SiteProfile.AUTO_RESET_INTERVAL_CHOICES]
        ar_interval = int(ar_interval_raw) if ar_interval_raw.isdigit() and int(ar_interval_raw) in valid_ar else 60
        profile.auto_reset_interval_minutes = ar_interval
        profile.save(update_fields=["auto_reset_interval_minutes"])

        # Đồng bộ Celery Beat schedule cho auto-reset
        _sync_auto_reset_schedule(ar_interval, enabled=bool(ar_ids))

        # ── Thông số kỹ thuật nhà máy ────────────────────
        decimal_fields = [
            "nwl", "dwl", "dfwl", "z_dam_crest", "z_tailwater",
            "q_max_total", "p_rated", "p_overload", "turbine_eta",
            "q_spill_design", "watershed_area_km2", "curve_number",
        ]
        plant_update_fields = []
        for field in decimal_fields:
            raw = request.POST.get(field, "").strip()
            if raw == "":
                setattr(profile, field, None)
            else:
                try:
                    setattr(profile, field, float(raw))
                except ValueError:
                    pass
            plant_update_fields.append(field)

        turbine_count_raw = request.POST.get("turbine_count", "").strip()
        if turbine_count_raw.isdigit() and int(turbine_count_raw) > 0:
            profile.turbine_count = int(turbine_count_raw)
        plant_update_fields.append("turbine_count")

        profile.save(update_fields=plant_update_fields)

        messages.success(request, "Đã lưu cài đặt dự án.")
        return redirect(reverse_lazy("project-settings"))


class RainfallResetManualView(LoginRequiredMixin, View):
    """
    POST /project-settings/rainfall-reset/<station_id>/manual/
    Gửi lệnh reset DI1 thủ công ngay lập tức cho 1 trạm.
    Trả về JSON để JS cập nhật UI không reload trang.
    """
    login_url = reverse_lazy("login")

    def post(self, request, station_id, *args, **kwargs):
        if not _can_write(request.user):
            return JsonResponse({"ok": False, "error": "Không đủ quyền"}, status=403)

        from datetime import date
        from django.utils import timezone as dj_tz
        from station.models.rainfall_reset import RainfallResetLog
        from mqtt_service.config_publisher import send_cmd

        try:
            station = Station.objects.get(pk=station_id)
        except Station.DoesNotExist:
            return JsonResponse({"ok": False, "error": "Trạm không tồn tại"}, status=404)

        today = date.today()
        # Tạo mới hoặc cập nhật lại log hôm nay về pending
        log, _ = RainfallResetLog.objects.update_or_create(
            station=station,
            reset_date=today,
            defaults={
                "cmd_id": uuid.uuid4(),
                "status": RainfallResetLog.STATUS_PENDING,
                "sent_at": dj_tz.now(),
                "acked_at": None,
                "retry_count": 0,
            },
        )

        payload = {
            "cmd": "reset_di",
            "cmd_id": str(log.cmd_id),
            "channel": "DI1",
        }
        sent = send_cmd(station.device_id, payload)

        logger.info(
            "[ManualReset] %s → %s (send=%s)",
            request.user, station.device_id, sent,
        )

        return JsonResponse({
            "ok": sent,
            "station_id": station_id,
            "cmd_id": str(log.cmd_id),
            "status": log.status,
            "retry_count": log.retry_count,
        })


class AutoResetManualView(LoginRequiredMixin, View):
    """
    POST /project-settings/auto-reset/<station_id>/manual/
    Gửi lệnh {"cmd": "reset"} thủ công ngay lập tức cho 1 trạm.
    Trả về JSON (sent_at ISO) để JS cập nhật UI không reload trang.
    """
    login_url = reverse_lazy("login")

    def post(self, request, station_id, *args, **kwargs):
        if not _can_write(request.user):
            return JsonResponse({"ok": False, "error": "Không đủ quyền"}, status=403)

        from django.utils import timezone as dj_tz
        from station.models.auto_reset_log import AutoResetLog
        from mqtt_service.config_publisher import send_cmd

        try:
            station = Station.objects.get(pk=station_id)
        except Station.DoesNotExist:
            return JsonResponse({"ok": False, "error": "Trạm không tồn tại"}, status=404)

        sent = send_cmd(station.device_id, {"cmd": "reset"})
        now = dj_tz.now()
        AutoResetLog.objects.create(station=station, source=AutoResetLog.SOURCE_MANUAL, success=bool(sent))

        logger.info("[AutoResetManual] %s → %s (ok=%s)", request.user, station.device_id, sent)

        return JsonResponse({
            "ok": bool(sent),
            "station_id": station_id,
            "sent_at": now.isoformat(),
        })
