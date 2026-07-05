from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView, UpdateView

from ..forms import LoginForm, ProfileUpdateForm
from ..models import Profile
from ..models.calculated import CalculatedReading, CalculatedValue
from ..models.watershed import WatershedZone
from .monitor import DATA_KEY_MAP, _get_rain_station_cvs


class UserLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault('msg', None)
        return context

    def form_valid(self, form):
        remember = self.request.POST.get('remember')
        if not remember:
            self.request.session.set_expiry(0)
        else:
            self.request.session.set_expiry(1209600)
        return super().form_valid(form)


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('login')


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'
    login_url = reverse_lazy('login')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['segment'] = 'dashboard'

        data = {}
        for tpl_key, cv_code in DATA_KEY_MAP.items():
            qs = (
                CalculatedReading.objects
                .filter(calculated_value__code=cv_code)
                .select_related('calculated_value')
                .order_by('-measured_at')[:2]
            )
            readings = list(qs)
            if readings:
                cur = readings[0]
                prev = readings[1] if len(readings) > 1 else None
                cur_val = float(cur.result_value)
                trend = None
                if prev:
                    diff = cur_val - float(prev.result_value)
                    if diff > 0.001:
                        trend = 'up'
                    elif diff < -0.001:
                        trend = 'down'
                    else:
                        trend = 'stable'
                data[tpl_key] = {
                    'value': cur.result_value,
                    'time': cur.measured_at,
                    'unit': cur.calculated_value.unit,
                    'trend': trend,
                }
            else:
                data[tpl_key] = None

        # Q phát = Q_H1 + Q_H2
        q_h1, q_h2 = data.get('Q_H1'), data.get('Q_H2')
        if q_h1 or q_h2:
            data['Q_phat'] = {'value': (q_h1['value'] if q_h1 else 0) + (q_h2['value'] if q_h2 else 0), 'time': (q_h1 or q_h2)['time'], 'unit': 'm³/s'}

        # Q xả tổng = Q_Tran + Q_XTT
        q_tran, q_xtt = data.get('Q_Tran'), data.get('Q_XTT')
        if q_tran or q_xtt:
            data['Q_xa'] = {'value': (q_tran['value'] if q_tran else 0) + (q_xtt['value'] if q_xtt else 0), 'time': (q_tran or q_xtt)['time'], 'unit': 'm³/s'}

        # Mưa lưu vực: trung bình các trạm online
        rain_values, rain_time = [], None
        for cv in _get_rain_station_cvs():
            r = (
                CalculatedReading.objects
                .filter(calculated_value=cv)
                .order_by('-measured_at')
                .first()
            )
            if r:
                rain_values.append(float(r.result_value))
                if rain_time is None or r.measured_at > rain_time:
                    rain_time = r.measured_at
        if rain_values and rain_time:
            data['rain'] = {'value': round(sum(rain_values) / len(rain_values), 1), 'time': rain_time, 'unit': 'mm'}
        else:
            data['rain'] = None

        context['data'] = data
        timestamps = [v['time'] for v in data.values() if v and v.get('time')]
        context['kpi_updated_at'] = max(timestamps) if timestamps else None

        # Zone ID cho Meteoblue rain grid
        zone = WatershedZone.objects.first()
        context['zone_id'] = zone.pk if zone else ''

        return context


class UserProfileView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile.html'
    success_url = reverse_lazy('profile')
    login_url = reverse_lazy('login')

    def get_object(self, queryset=None):
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Đã cập nhật hồ sơ thành công.')
        return response

    def form_invalid(self, form):
        messages.error(self.request, 'Dữ liệu hồ sơ chưa hợp lệ. Vui lòng kiểm tra lại.')
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['segment'] = 'profile'
        context['profile'] = self.object
        context['profile_form'] = context['form']
        return context
