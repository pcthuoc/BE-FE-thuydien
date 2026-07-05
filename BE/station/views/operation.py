import json
import logging
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView

from ..models import Station
from ..models.calculated import CalculatedValue
from ..models.operation import OperationPlan, OperationScheduleRow, ScheduleRowUnit

logger = logging.getLogger(__name__)


def _get_station():
    """Trả về trạm mặc định (trạm duy nhất hoặc trạm đầu tiên)."""
    return Station.objects.order_by('id').first()


def _get_turbines():
    return list(CalculatedValue.objects.filter(is_turbine=True).order_by('id'))


class OperationPlanListView(LoginRequiredMixin, TemplateView):
    """
    Trang vận hành hồ chứa — hiển thị danh sách kế hoạch và form tạo/chỉnh sửa.
    """
    template_name = 'station/operation_plan.html'
    login_url = '/accounts/login/'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        station = _get_station()
        turbines = _get_turbines()

        plans = OperationPlan.objects.filter(station=station).prefetch_related(
            'schedule', 'schedule__units', 'schedule__units__turbine'
        )

        # Nếu URL có ?edit=<pk> → load đúng plan đó
        edit_pk = self.request.GET.get('edit')
        if edit_pk:
            editing_plan = plans.filter(pk=edit_pk).first()
        else:
            active_plan = plans.filter(status=OperationPlan.STATUS_ACTIVE).first()
            draft_plan  = plans.filter(status=OperationPlan.STATUS_DRAFT).order_by('-updated_at').first()
            editing_plan = active_plan or draft_plan

        # Serialize schedule rows để truyền vào JS
        schedule_json = []
        if editing_plan:
            for row in editing_plan.schedule.order_by('order'):
                units_data = {
                    str(u.turbine_id): str(u.p_mw) if u.p_mw is not None else ''
                    for u in row.units.all()
                }
                schedule_json.append({
                    'time_start': row.time_start.strftime('%H:%M'),
                    'time_end': row.time_end.strftime('%H:%M'),
                    'units': units_data,
                })

        ctx.update({
            'segment': 'operation-plan',
            'station': station,
            'turbines': turbines,
            'turbines_json': json.dumps([
                {'id': t.id, 'code': t.code, 'name': t.name} for t in turbines
            ]),
            'plans': plans.order_by('-apply_from')[:10],
            'editing_plan': editing_plan,
            'schedule_json': json.dumps(schedule_json),
            'scenario_choices': OperationPlan.SCENARIO_CHOICES,
            'inflow_choices': OperationPlan.INFLOW_CHOICES,
            'schedule_choices': OperationPlan.SCHEDULE_CHOICES,
            'recalc_choices': OperationPlan.RECALC_CHOICES,
        })
        return ctx


class OperationPlanSaveView(LoginRequiredMixin, View):
    """
    POST: Lưu kế hoạch vận hành (tạo mới hoặc cập nhật draft).
    Nhận JSON từ form JS.
    """
    login_url = '/accounts/login/'

    def post(self, request, *args, **kwargs):
        station = _get_station()
        if not station:
            return JsonResponse({'ok': False, 'error': 'Chưa có trạm nào trong hệ thống'}, status=400)

        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, Exception):
            return JsonResponse({'ok': False, 'error': 'Dữ liệu không hợp lệ'}, status=400)

        plan_id = data.get('plan_id')  # None = tạo mới
        action = data.get('action', 'save')  # 'save' | 'apply'

        # Validate apply_from
        apply_from_str = data.get('apply_from', '').strip()
        if not apply_from_str:
            return JsonResponse({'ok': False, 'error': 'Vui lòng nhập thời gian áp dụng'}, status=400)
        try:
            from django.utils.dateparse import parse_datetime
            apply_from = parse_datetime(apply_from_str)
            if apply_from is None:
                raise ValueError
            if timezone.is_naive(apply_from):
                apply_from = timezone.make_aware(apply_from)
        except (ValueError, Exception):
            return JsonResponse({'ok': False, 'error': 'Định dạng thời gian không hợp lệ'}, status=400)

        # inflow_manual_m3s
        inflow_manual_m3s = None
        if data.get('inflow_mode') == OperationPlan.INFLOW_MANUAL:
            try:
                inflow_manual_m3s = Decimal(str(data.get('inflow_manual_m3s', '')))
            except (InvalidOperation, Exception):
                return JsonResponse({'ok': False, 'error': 'Giá trị Q vào không hợp lệ'}, status=400)

        # Tìm hoặc tạo plan
        if plan_id:
            plan = get_object_or_404(OperationPlan, pk=plan_id, station=station)
            if plan.status == OperationPlan.STATUS_ACTIVE:
                # Không cho sửa trực tiếp plan đang active — clone thành draft
                plan = OperationPlan(station=station, status=OperationPlan.STATUS_DRAFT)
        else:
            plan = OperationPlan(station=station, status=OperationPlan.STATUS_DRAFT)

        plan.scenario_type = data.get('scenario_type', OperationPlan.SCENARIO_CUSTOM)
        plan.recalc_hours = int(data.get('recalc_hours', 4))
        plan.inflow_mode = data.get('inflow_mode', OperationPlan.INFLOW_FORECAST)
        plan.inflow_manual_m3s = inflow_manual_m3s
        plan.schedule_mode = data.get('schedule_mode', OperationPlan.SCHEDULE_FIXED)
        plan.apply_from = apply_from
        plan.note = data.get('note', '')
        plan.created_by = request.user
        plan.save()

        # Xoá toàn bộ schedule cũ rồi build lại
        plan.schedule.all().delete()
        rows_data = data.get('schedule', [])
        turbines = {str(t.id): t for t in _get_turbines()}

        for idx, row_data in enumerate(rows_data):
            row = OperationScheduleRow.objects.create(
                plan=plan,
                order=idx,
                time_start=row_data.get('time_start', '00:00'),
                time_end=row_data.get('time_end', '00:00'),
            )
            for turbine_id_str, p_val in row_data.get('units', {}).items():
                turbine = turbines.get(turbine_id_str)
                if turbine is None:
                    continue
                p_mw = None
                if p_val != '' and p_val is not None:
                    try:
                        p_mw = Decimal(str(p_val))
                    except InvalidOperation:
                        pass
                ScheduleRowUnit.objects.create(row=row, turbine=turbine, p_mw=p_mw)

        # Nếu action='apply' → đánh dấu active, hết hạn các plan cũ
        if action == 'apply':
            OperationPlan.objects.filter(
                station=station, status=OperationPlan.STATUS_ACTIVE
            ).update(status=OperationPlan.STATUS_EXPIRED)
            plan.status = OperationPlan.STATUS_ACTIVE
            plan.save(update_fields=['status'])

        return JsonResponse({
            'ok': True,
            'plan_id': plan.pk,
            'status': plan.status,
            'status_display': plan.get_status_display(),
        })


class OperationPlanDeleteView(LoginRequiredMixin, View):
    """DELETE /operation-plan/<pk>/delete/"""
    login_url = '/accounts/login/'

    def post(self, request, pk):
        station = _get_station()
        plan = get_object_or_404(OperationPlan, pk=pk, station=station)
        if plan.status == OperationPlan.STATUS_ACTIVE:
            return JsonResponse({'ok': False, 'error': 'Không thể xóa kế hoạch đang áp dụng'}, status=400)
        plan.delete()
        return JsonResponse({'ok': True})
