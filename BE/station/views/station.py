from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from ..forms import StationForm
from ..models import Profile, Station
from mqtt_service.device_manager import register_device, delete_device


def _can_write_station(user):
    if user.is_superuser:
        return True
    profile = getattr(user, "profile", None)
    if not profile:
        return False
    return profile.has_role(Profile.ROLE_ENGINEER)


class StationListView(LoginRequiredMixin, ListView):
    model = Station
    template_name = "station/list.html"
    context_object_name = "stations"
    login_url = reverse_lazy("login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["segment"] = "station-list"
        context["province_choices"] = Station.PROVINCE_CHOICES
        stations = context["stations"]
        context["online_count"] = sum(1 for s in stations if s.is_online)
        context["offline_count"] = sum(1 for s in stations if not s.is_online)
        return context


class StationCreateView(LoginRequiredMixin, CreateView):
    model = Station
    form_class = StationForm
    template_name = "station/form.html"
    success_url = reverse_lazy("station-list-page")
    login_url = reverse_lazy("login")
    def form_valid(self, form):
        if not _can_write_station(self.request.user):
            messages.error(self.request, "Bạn không đủ quyền để thêm trạm.")
            return redirect(self.success_url)
        # Sinh password trước khi save
        obj = form.save(commit=False)
        if not obj.mqtt_password:
            from mqtt_service.device_manager import _generate_device_password
            obj.mqtt_password = _generate_device_password()
        obj.save()
        form.instance = obj
        # Đăng ký device lên MQTT broker với pass đã sinh
        ok = register_device(obj.device_id, obj.mqtt_password)
        if ok:
            messages.success(
                self.request,
                f"Đã thêm trạm mới thành công.",
            )
        else:
            messages.warning(
                self.request,
                "Đã thêm trạm nhưng không thể đăng ký MQTT. Kiểm tra broker.",
            )
        return redirect(self.success_url)

    def form_invalid(self, form):
        error_text = "; ".join(
            f"{field}: {', '.join(errors)}" for field, errors in form.errors.items()
        )
        messages.error(self.request, f"Không thể thêm trạm. {error_text}")
        return redirect(self.success_url)

    def get(self, request, *args, **kwargs):
        return redirect(self.success_url)


class StationUpdateView(LoginRequiredMixin, UpdateView):
    model = Station
    form_class = StationForm
    template_name = "station/form.html"
    success_url = reverse_lazy("station-list-page")
    login_url = reverse_lazy("login")
    def form_valid(self, form):
        if not _can_write_station(self.request.user):
            messages.error(self.request, "Bạn không đủ quyền để cập nhật trạm.")
            return redirect(self.success_url)
        response = super().form_valid(form)
        messages.success(self.request, "Đã cập nhật thông tin trạm.")
        return response

    def form_invalid(self, form):
        error_text = "; ".join(
            f"{field}: {', '.join(errors)}" for field, errors in form.errors.items()
        )
        messages.error(self.request, f"Không thể cập nhật trạm. {error_text}")
        return redirect(self.success_url)

    def get(self, request, *args, **kwargs):
        return redirect(self.success_url)


class StationListCopyView(LoginRequiredMixin, ListView):
    model = Station
    template_name = "station/list_copy.html"
    context_object_name = "stations"
    login_url = reverse_lazy("login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["segment"] = "station-list"
        context["province_choices"] = Station.PROVINCE_CHOICES
        stations = context["stations"]
        context["online_count"] = sum(1 for s in stations if s.is_online)
        context["offline_count"] = sum(1 for s in stations if not s.is_online)
        return context


class StationDeleteView(LoginRequiredMixin, DeleteView):
    model = Station
    success_url = reverse_lazy("station-list-page")
    login_url = reverse_lazy("login")

    def post(self, request, *args, **kwargs):
        if not _can_write_station(request.user):
            messages.error(request, "Bạn không đủ quyền để xóa trạm.")
            return redirect(self.success_url)
        self.object = self.get_object()
        station_name = self.object.name
        device_id = self.object.device_id
        self.object.delete()
        # Xóa device khỏi MQTT broker
        delete_device(device_id)
        messages.success(request, f"Đã xóa trạm '{station_name}' thành công.")
        return redirect(self.success_url)

    def get(self, request, *args, **kwargs):
        return redirect(self.success_url)
