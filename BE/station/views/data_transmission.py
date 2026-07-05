import json
from django.contrib.sites.models import Site
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import ListView, DetailView, TemplateView

from ..models import Profile, Station, StationSensor, CalculatedValue
from ..models.data_transmission import (
    DataTransmission,
    DataTransmissionFactor,
    DataTransmissionSession,
    SESSION_STATUS_CHOICES,
    RECEIVER_CHOICES,
    FACTOR_TYPE_CHOICES,
    DATA_TYPE_CHOICES,
    TRANSMISSION_STATUS_CHOICES,
    SYMBOL_TYPE_CHOICES,
    DATA_FORMAT_CHOICES,
    TRANS_OBJ_CHOICES,
    SYMBOL_TYPE_OBJ_MAP,
    OBJ_TYPE_TO_CV_CODE,
)


def _can_write_transmission(user):
    if user.is_superuser:
        return True
    profile = getattr(user, "profile", None)
    if not profile:
        return False
    return profile.has_role(Profile.ROLE_ENGINEER)


def _resolve_cv(symbol_type, transmission_objects):
    """Tự động tìm CalculatedValue từ (symbol_type, đối tượng đầu tiên)."""
    from station.models.calculated import CalculatedValue
    if not transmission_objects:
        return None
    first_obj = transmission_objects[0]
    cv_code = OBJ_TYPE_TO_CV_CODE.get((symbol_type, first_obj))
    if not cv_code:
        return None
    return CalculatedValue.objects.filter(code=cv_code).first()


# ══════════════════════════════════════════════════════════════════
# DataTransmission: List + Create
# ══════════════════════════════════════════════════════════════════

class DataTransmissionListView(LoginRequiredMixin, ListView):
    model = DataTransmission
    template_name = "transmission/list.html"
    context_object_name = "transmissions"
    login_url = reverse_lazy("login")

    def get_queryset(self):
        return (
            DataTransmission.objects
            .select_related("station")
            .prefetch_related("factors__calculated_value", "factors__station_sensor")
            .order_by("created_at")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["segment"] = "data-transmission"
        ctx["receiver_choices"] = RECEIVER_CHOICES
        ctx["factor_type_choices"] = FACTOR_TYPE_CHOICES
        ctx["data_type_choices"] = DATA_TYPE_CHOICES
        ctx["status_choices"] = TRANSMISSION_STATUS_CHOICES
        ctx["symbol_type_choices"] = SYMBOL_TYPE_CHOICES
        ctx["data_format_choices"] = DATA_FORMAT_CHOICES
        ctx["trans_obj_choices"] = TRANS_OBJ_CHOICES
        ctx["symbol_type_obj_map"] = json.dumps(SYMBOL_TYPE_OBJ_MAP)
        ctx["default_station"] = Station.objects.first()
        ctx["site_name"] = Site.objects.get_current().name
        ctx["calculated_values"] = CalculatedValue.objects.filter(is_active=True)
        ctx["station_sensors"] = StationSensor.objects.all()
        return ctx


@login_required
@require_POST
def data_transmission_create(request):
    if not _can_write_transmission(request.user):
        messages.error(request, "Bạn không đủ quyền.")
        return redirect("data-transmission")

    station = Station.objects.first()
    if not station:
        messages.error(request, "Chưa có thủy điện nào trong hệ thống.")
        return redirect("data-transmission")

    DataTransmission.objects.create(
        station=station,
        name=request.POST.get("name", "").strip(),
        receiver_type=request.POST.get("receiver_type", ""),
        province_code=request.POST.get("province_code", "").strip(),
        plant_symbol=request.POST.get("plant_symbol", "").strip(),
        endpoint_url=request.POST.get("endpoint_url", "").strip(),
        username=request.POST.get("username", "").strip(),
        password=request.POST.get("password", ""),
        interval_minutes=int(request.POST.get("interval_minutes", 15) or 15),
        delay_minutes=int(request.POST.get("delay_minutes", 0) or 0),
        is_active=request.POST.get("is_active") == "on",
    )
    messages.success(request, "Đã thêm cấu hình truyền dữ liệu.")
    return redirect("data-transmission")


# ══════════════════════════════════════════════════════════════════
# DataTransmission: Update + Delete
# ══════════════════════════════════════════════════════════════════

@login_required
@require_POST
def data_transmission_update(request, pk):
    if not _can_write_transmission(request.user):
        messages.error(request, "Bạn không đủ quyền.")
        return redirect("data-transmission")

    trans = get_object_or_404(DataTransmission, pk=pk)

    trans.name = request.POST.get("name", "").strip()
    trans.receiver_type = request.POST.get("receiver_type", trans.receiver_type)
    trans.province_code = request.POST.get("province_code", "").strip()
    trans.plant_symbol = request.POST.get("plant_symbol", "").strip()
    trans.endpoint_url = request.POST.get("endpoint_url", "").strip()
    trans.username = request.POST.get("username", "").strip()
    trans.password = request.POST.get("password", "")
    trans.interval_minutes = int(request.POST.get("interval_minutes", 15) or 15)
    trans.delay_minutes = int(request.POST.get("delay_minutes", 0) or 0)
    trans.is_active = request.POST.get("is_active") == "on"
    trans.save()

    messages.success(request, "Đã cập nhật cấu hình truyền dữ liệu.")
    return redirect("data-transmission")


@login_required
@require_POST
def data_transmission_delete(request, pk):
    if not _can_write_transmission(request.user):
        messages.error(request, "Bạn không đủ quyền.")
        return redirect("data-transmission")

    trans = get_object_or_404(DataTransmission, pk=pk)
    trans.delete()
    messages.success(request, "Đã xóa cấu hình truyền dữ liệu.")
    return redirect("data-transmission")


# ══════════════════════════════════════════════════════════════════
# DataTransmissionFactor: CRUD
# ══════════════════════════════════════════════════════════════════

@login_required
@require_POST
def factor_create(request, transmission_id):
    if not _can_write_transmission(request.user):
        messages.error(request, "Bạn không đủ quyền.")
        return redirect("data-transmission")

    trans = get_object_or_404(DataTransmission, pk=transmission_id)

    from decimal import Decimal, InvalidOperation
    def _to_dec(val):
        try: return Decimal(val) if val else None
        except InvalidOperation: return None

    from station.models.calculated import CalculatedValue, StationSensor

    cv_id     = request.POST.get("calculated_value_id", "").strip()
    sensor_id = request.POST.get("station_sensor_id", "").strip()
    symbol_type = request.POST.get("symbol_type", "")
    trans_objs  = request.POST.getlist("transmission_objects")

    if cv_id:
        cv = CalculatedValue.objects.filter(pk=cv_id).first()
    else:
        cv = _resolve_cv(symbol_type, trans_objs)
    sensor = StationSensor.objects.filter(pk=sensor_id).first()   if sensor_id else None

    DataTransmissionFactor.objects.create(
        transmission=trans,
        factor_type=request.POST.get("factor_type", ""),
        data_type=request.POST.get("data_type", "instant"),
        status=request.POST.get("status", "test"),
        symbol=request.POST.get("symbol", "").strip(),
        symbol_type=symbol_type,
        sub_symbol=request.POST.get("sub_symbol", "").strip(),
        data_format=request.POST.get("data_format", ""),
        unit=request.POST.get("unit", "").strip(),
        transmission_objects=trans_objs,
        longitude=_to_dec(request.POST.get("longitude", "").strip()),
        latitude=_to_dec(request.POST.get("latitude", "").strip()),
        calculated_value=cv,
        station_sensor=sensor,
    )
    messages.success(request, "Đã thêm yếu tố truyền.")
    return redirect("data-transmission")


@login_required
@require_POST
def factor_update(request, transmission_id, factor_id):
    if not _can_write_transmission(request.user):
        messages.error(request, "Bạn không đủ quyền.")
        return redirect("data-transmission")

    trans = get_object_or_404(DataTransmission, pk=transmission_id)
    factor = get_object_or_404(DataTransmissionFactor, pk=factor_id, transmission=trans)

    factor.factor_type = request.POST.get("factor_type", factor.factor_type)
    factor.data_type = request.POST.get("data_type", factor.data_type)
    factor.status = request.POST.get("status", factor.status)
    factor.symbol = request.POST.get("symbol", factor.symbol).strip()
    factor.symbol_type = request.POST.get("symbol_type", factor.symbol_type)
    factor.sub_symbol = request.POST.get("sub_symbol", factor.sub_symbol).strip()
    factor.data_format = request.POST.get("data_format", factor.data_format)
    factor.unit = request.POST.get("unit", factor.unit).strip()
    if request.POST.get("_obj_present"):
        factor.transmission_objects = request.POST.getlist("transmission_objects")
    from decimal import Decimal, InvalidOperation
    def _to_dec(val):
        try: return Decimal(val) if val else None
        except InvalidOperation: return None
    factor.longitude = _to_dec(request.POST.get("longitude", "").strip())
    factor.latitude = _to_dec(request.POST.get("latitude", "").strip())
    factor.save()

    messages.success(request, "Đã cập nhật yếu tố truyền.")
    return redirect("data-transmission")


@login_required
@require_POST
def factor_delete(request, transmission_id, factor_id):
    if not _can_write_transmission(request.user):
        messages.error(request, "Bạn không đủ quyền.")
        return redirect("data-transmission")

    trans = get_object_or_404(DataTransmission, pk=transmission_id)
    factor = get_object_or_404(DataTransmissionFactor, pk=factor_id, transmission=trans)
    factor.delete()

    messages.success(request, "Đã xóa yếu tố truyền.")
    return redirect("data-transmission")


# ══════════════════════════════════════════════════════════════════
# Placeholder: Logs + Backfill (chưa triển khai)
# ══════════════════════════════════════════════════════════════════

@login_required
def data_transmission_logs(request, pk):
    trans = get_object_or_404(DataTransmission, pk=pk)
    messages.info(request, "Chức năng xem log đang được phát triển.")
    return redirect("data-transmission")


# ── Lịch sử phiên truyền (JSON API cho modal) ─────────────────────

@login_required
def transmission_sessions(request, pk):
    """JSON API: danh sách phiên truyền có lọc ngày / trạng thái."""
    trans = get_object_or_404(DataTransmission, pk=pk)

    date_str = request.GET.get('date', '')
    status   = request.GET.get('status', '')
    page     = max(int(request.GET.get('page', 1)), 1)
    per_page = 20

    qs = trans.sessions.prefetch_related('logs__factor')

    if date_str:
        try:
            from datetime import date as _date
            d = _date.fromisoformat(date_str)
            qs = qs.filter(scheduled_at__date=d)
        except ValueError:
            pass
    if status:
        qs = qs.filter(status=status)

    total    = qs.count()
    sessions = qs[(page - 1) * per_page: page * per_page]

    data = []
    for s in sessions:
        logs_qs = (
            s.logs.exclude(factor=None)
             .select_related('factor')
             .order_by('factor__symbol_type')
        )
        logs_detail = []
        seen = set()
        for lg in logs_qs:
            key = (lg.factor.symbol_type, lg.factor.symbol)
            if key in seen:
                continue
            seen.add(key)
            logs_detail.append({
                'symbol_type': lg.factor.symbol_type,
                'symbol':      lg.factor.symbol,
                'value':       float(lg.value) if lg.value is not None else None,
                'unit':        lg.factor.unit or '',
                'status':      lg.status,
                'error':       lg.error_message or '',
            })
        data.append({
            'id':           s.pk,
            'scheduled_at': timezone.localtime(s.scheduled_at).strftime('%H:%M:%S'),
            'scheduled_date': timezone.localtime(s.scheduled_at).strftime('%d/%m/%Y'),
            'triggered_by': s.triggered_by,
            'status':        s.status,
            'status_display': dict(SESSION_STATUS_CHOICES).get(s.status, s.status),
            'ok':   s.ok_count,
            'fail': s.fail_count,
            'skip': s.skip_count,
            'factors': [lg['symbol_type'] for lg in logs_detail],
            'logs':    logs_detail,
        })

    return JsonResponse({
        'transmission_name': trans.name,
        'sessions':  data,
        'total':     total,
        'page':      page,
        'per_page':  per_page,
        'pages':     max((total + per_page - 1) // per_page, 1),
    })


@login_required
@require_POST
def transmission_session_retry(request, session_pk):
    """Retry 1 phiên truyền cụ thể (gửi lại đúng thời điểm scheduled_at)."""
    if not _can_write_transmission(request.user):
        return JsonResponse({'error': 'Không có quyền'}, status=403)

    session = get_object_or_404(DataTransmissionSession, pk=session_pk)
    trans   = session.transmission

    from station.services.sotnmt_transmitter import transmit_all
    stats = transmit_all(trans, now=session.scheduled_at, triggered_by='manual')

    return JsonResponse({'success': True, 'stats': stats})


@login_required
@require_POST
def data_transmission_backfill(request, pk):
    trans = get_object_or_404(DataTransmission, pk=pk)
    messages.info(request, "Chức năng bù dữ liệu đang được phát triển.")
    return redirect("data-transmission")


# ══════════════════════════════════════════════════════════════════
# DataTransmission: Status page (TRẠNG THÁI TRUYỀN DỮ LIỆU)
# ══════════════════════════════════════════════════════════════════

class DataTransmissionStatusView(LoginRequiredMixin, TemplateView):
    """
    Trang tổng quan trạng thái truyền dữ liệu — giống giao diện WeatherPlus.
    Hiển thị từng DataTransmission dạng card + bảng factor chi tiết.
    """
    template_name = "transmission/status.html"
    login_url = reverse_lazy("login")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["segment"] = "data-transmission-status"
        ctx["site_name"] = Site.objects.get_current().name
        ctx["transmissions"] = (
            DataTransmission.objects
            .select_related("station")
            .prefetch_related("factors__calculated_value", "factors__station_sensor")
            .order_by("created_at")
        )
        ctx["receiver_choices"] = RECEIVER_CHOICES
        ctx["factor_type_choices"] = FACTOR_TYPE_CHOICES
        ctx["symbol_type_choices"] = SYMBOL_TYPE_CHOICES
        ctx["data_format_choices"] = DATA_FORMAT_CHOICES
        ctx["status_choices"] = TRANSMISSION_STATUS_CHOICES
        ctx["calculated_values"] = CalculatedValue.objects.filter(is_active=True)
        return ctx


@login_required
@require_POST
def factor_update_symbol(request, transmission_id, factor_id):
    """Cập nhật thông tin ký hiệu của factor qua AJAX."""
    trans = get_object_or_404(DataTransmission, pk=transmission_id)
    factor = get_object_or_404(DataTransmissionFactor, pk=factor_id, transmission=trans)

    factor.symbol = request.POST.get("symbol", factor.symbol).strip()
    factor.symbol_type = request.POST.get("symbol_type", factor.symbol_type)
    factor.sub_symbol = request.POST.get("sub_symbol", factor.sub_symbol).strip()
    factor.data_format = request.POST.get("data_format", factor.data_format)
    factor.status = request.POST.get("status", factor.status)
    factor.unit = request.POST.get("unit", factor.unit).strip()
    if request.POST.get("_obj_present"):
        factor.transmission_objects = request.POST.getlist("transmission_objects")

    lon = request.POST.get("longitude", "").strip()
    lat = request.POST.get("latitude", "").strip()
    from decimal import Decimal, InvalidOperation
    try:
        factor.longitude = Decimal(lon) if lon else None
    except InvalidOperation:
        pass
    try:
        factor.latitude = Decimal(lat) if lat else None
    except InvalidOperation:
        pass

    # Nguồn dữ liệu — auto-resolve từ symbol_type + transmission_objects
    from station.models.calculated import CalculatedValue, StationSensor
    cv_id     = request.POST.get("calculated_value_id", "").strip()
    sensor_id = request.POST.get("station_sensor_id", "").strip()
    if "calculated_value_id" in request.POST:
        factor.calculated_value = CalculatedValue.objects.filter(pk=cv_id).first() if cv_id else None
    else:
        # Auto-link từ (symbol_type, đối tượng truyền)
        resolved = _resolve_cv(factor.symbol_type, factor.transmission_objects)
        if resolved is not None:
            factor.calculated_value = resolved
    if "station_sensor_id" in request.POST:
        factor.station_sensor = StationSensor.objects.filter(pk=sensor_id).first() if sensor_id else None

    factor.save()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True})

    messages.success(request, "Đã cập nhật yếu tố truyền.")
    return redirect("data-transmission")
