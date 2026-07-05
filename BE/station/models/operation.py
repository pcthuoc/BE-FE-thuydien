from django.conf import settings
from django.db import models


class OperationPlan(models.Model):
    """
    Kế hoạch vận hành hồ chứa — 1 kịch bản do người dùng tạo hoặc hệ thống đề xuất.

    Workflow:
        status='draft'   → người dùng chỉnh sửa lịch chạy máy
        status='active'  → đang áp dụng (chỉ 1 plan active tại 1 thời điểm)
        status='expired' → đã qua apply_from hoặc bị thay thế
    """

    SCENARIO_RECOMMENDED = 'recommended'
    SCENARIO_CUSTOM = 'custom'
    SCENARIO_CHOICES = [
        (SCENARIO_RECOMMENDED, 'Theo khuyến nghị hệ thống'),
        (SCENARIO_CUSTOM, 'Tùy chỉnh thủ công'),
    ]

    INFLOW_MANUAL = 'manual'
    INFLOW_FORECAST = 'forecast'
    INFLOW_CHOICES = [
        (INFLOW_MANUAL, 'Nhập tay (cố định)'),
        (INFLOW_FORECAST, 'Theo dự báo mưa (SCS-CN)'),
    ]

    SCHEDULE_FIXED = 'fixed'
    SCHEDULE_DAILY_CYCLE = 'daily_cycle'
    SCHEDULE_RECOMMENDED = 'recommended'
    SCHEDULE_CHOICES = [
        (SCHEDULE_FIXED, 'Chạy theo lịch cố định'),
        (SCHEDULE_DAILY_CYCLE, 'Chu kỳ hàng ngày'),
        (SCHEDULE_RECOMMENDED, 'Theo khuyến nghị hệ thống'),
    ]

    STATUS_DRAFT = 'draft'
    STATUS_ACTIVE = 'active'
    STATUS_EXPIRED = 'expired'
    STATUS_CHOICES = [
        (STATUS_DRAFT, 'Nháp'),
        (STATUS_ACTIVE, 'Đang áp dụng'),
        (STATUS_EXPIRED, 'Đã hết hạn'),
    ]

    RECALC_CHOICES = [
        (1, 'Mỗi 1 giờ'),
        (2, 'Mỗi 2 giờ'),
        (4, 'Mỗi 4 giờ'),
        (8, 'Mỗi 8 giờ'),
        (24, 'Mỗi 24 giờ'),
    ]

    station = models.ForeignKey(
        'station.Station',
        on_delete=models.CASCADE,
        related_name='operation_plans',
        verbose_name='Trạm',
    )

    # ── Cài đặt kịch bản ─────────────────────────────────
    scenario_type = models.CharField(
        max_length=20,
        choices=SCENARIO_CHOICES,
        default=SCENARIO_CUSTOM,
        verbose_name='Kịch bản vận hành',
    )
    recalc_hours = models.PositiveSmallIntegerField(
        choices=RECALC_CHOICES,
        default=4,
        verbose_name='Thời gian tính toán lại',
        help_text='Sau N giờ lấy Z_hồ thực tế, hiệu chỉnh lại dự báo',
    )

    # ── Lượng nước về hồ ─────────────────────────────────
    inflow_mode = models.CharField(
        max_length=20,
        choices=INFLOW_CHOICES,
        default=INFLOW_FORECAST,
        verbose_name='Cài đặt lượng nước về hồ',
    )
    inflow_manual_m3s = models.DecimalField(
        max_digits=10, decimal_places=3,
        null=True, blank=True,
        verbose_name='Q vào thủ công (m³/s)',
        help_text='Chỉ dùng khi inflow_mode=manual',
    )

    # ── Lịch chạy máy ────────────────────────────────────
    schedule_mode = models.CharField(
        max_length=20,
        choices=SCHEDULE_CHOICES,
        default=SCHEDULE_FIXED,
        verbose_name='Cài đặt lịch chạy máy',
    )

    # ── Thời gian áp dụng & trạng thái ───────────────────
    apply_from = models.DateTimeField(
        verbose_name='Thời gian áp dụng',
        help_text='Kế hoạch bắt đầu có hiệu lực từ thời điểm này',
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_DRAFT,
        verbose_name='Trạng thái',
    )

    # ── Metadata ──────────────────────────────────────────
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='operation_plans',
        verbose_name='Người tạo',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    note = models.TextField(blank=True, default='', verbose_name='Ghi chú')

    class Meta:
        ordering = ['-apply_from']
        verbose_name = 'Kế hoạch vận hành'
        verbose_name_plural = 'Kế hoạch vận hành'

    def __str__(self):
        return (
            f'[{self.get_status_display()}] {self.station.name} — '
            f'{self.apply_from.strftime("%d/%m/%Y %H:%M")}'
        )


class OperationScheduleRow(models.Model):
    """
    Một dòng trong bảng lịch chạy máy — định nghĩa khung giờ vận hành.
    Các tổ máy chạy trong khung giờ này nằm trong ScheduleRowUnit.
    """

    plan = models.ForeignKey(
        OperationPlan,
        on_delete=models.CASCADE,
        related_name='schedule',
        verbose_name='Kế hoạch',
    )
    order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Thứ tự dòng',
    )
    time_start = models.TimeField(verbose_name='Giờ bắt đầu')
    time_end = models.TimeField(verbose_name='Giờ kết thúc')

    class Meta:
        ordering = ['plan', 'order']
        verbose_name = 'Dòng lịch vận hành'
        verbose_name_plural = 'Dòng lịch vận hành'

    def __str__(self):
        return f'Plan#{self.plan_id} row#{self.order} {self.time_start}–{self.time_end}'

    @property
    def total_power_mw(self):
        """Tổng công suất MW của tất cả tổ máy trong khung giờ này."""
        return sum(
            u.p_mw for u in self.units.all() if u.p_mw is not None
        )


class ScheduleRowUnit(models.Model):
    """
    Một tổ máy trong một dòng lịch.
    turbine → CalculatedValue có is_turbine=True (Q_H1, Q_H2, ...)
    """

    row = models.ForeignKey(
        OperationScheduleRow,
        on_delete=models.CASCADE,
        related_name='units',
        verbose_name='Dòng lịch',
    )
    turbine = models.ForeignKey(
        'station.CalculatedValue',
        on_delete=models.CASCADE,
        related_name='schedule_units',
        limit_choices_to={'is_turbine': True},
        verbose_name='Tổ máy',
    )
    p_mw = models.DecimalField(
        max_digits=7, decimal_places=2,
        null=True, blank=True,
        verbose_name='Công suất (MW)',
        help_text='null = tổ không chạy trong khung giờ này',
    )

    class Meta:
        unique_together = ('row', 'turbine')
        verbose_name = 'Tổ máy trong lịch'
        verbose_name_plural = 'Tổ máy trong lịch'

    def __str__(self):
        return f'Row#{self.row_id} — {self.turbine.code}: {self.p_mw} MW'
