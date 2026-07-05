from django.contrib.sites.models import Site
from django.db import models
from station.models.station import Station


class SiteProfile(models.Model):
    """Mở rộng Site — cài đặt toàn dự án."""

    # ── Xử lý Q vào âm ──────────────────────────────────
    NEGATIVE_FLOW_KEEP = 'keep'
    NEGATIVE_FLOW_APPROXIMATE = 'approximate'
    NEGATIVE_FLOW_ZERO = 'zero'
    NEGATIVE_FLOW_CHOICES = [
        (NEGATIVE_FLOW_KEEP, 'Giữ nguyên giá trị âm'),
        (NEGATIVE_FLOW_APPROXIMATE, 'Gán bằng xấp xỉ giá trị dương gần nhất'),
        (NEGATIVE_FLOW_ZERO, 'Gán bằng 0'),
    ]

    # ── Khoảng thời gian T2-T1 ──────────────────────────
    DELTA_T_1MIN  = 60
    DELTA_T_5MIN  = 300
    DELTA_T_15MIN = 900
    DELTA_T_CHOICES = [
        (DELTA_T_1MIN,  '1 phút'),
        (DELTA_T_5MIN,  '5 phút'),
        (DELTA_T_15MIN, '15 phút'),
    ]

    # ── Chu kỳ chạy engine tính toán ────────────────────
    CALC_INTERVAL_1MIN = 1
    CALC_INTERVAL_5MIN = 5
    CALC_INTERVAL_10MIN = 10
    CALC_INTERVAL_15MIN = 15
    CALC_INTERVAL_CHOICES = [
        (CALC_INTERVAL_1MIN, '1 phút'),
        (CALC_INTERVAL_5MIN, '5 phút'),
        (CALC_INTERVAL_10MIN, '10 phút'),
        (CALC_INTERVAL_15MIN, '15 phút'),
    ]

    site = models.OneToOneField(Site, on_delete=models.CASCADE, related_name='profile')
    default_station = models.ForeignKey(
        Station, on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Thủy điện mặc định',
    )

    # ── Cài đặt tính toán lưu lượng vào ────────────────
    delta_t_seconds = models.IntegerField(
        verbose_name='Khoảng thời gian Δt trong công thức cân bằng nước (giây)',
        choices=DELTA_T_CHOICES,
        default=DELTA_T_15MIN,
    )
    moving_avg_points = models.IntegerField(
        verbose_name='Số điểm tính lưu lượng trung bình trượt',
        default=1,
    )
    negative_flow_handling = models.CharField(
        verbose_name='Phương pháp xử lý lưu lượng vào sau khi tính toán',
        max_length=20,
        choices=NEGATIVE_FLOW_CHOICES,
        default=NEGATIVE_FLOW_APPROXIMATE,
    )
    calc_interval_minutes = models.IntegerField(
        verbose_name='Chu kỳ tính toán (phút)',
        choices=CALC_INTERVAL_CHOICES,
        default=CALC_INTERVAL_15MIN,
    )

    # ── Cảm biến mưa (DI1) — chọn trạm nào cần reset 0h ────
    rainfall_stations = models.ManyToManyField(
        'station.Station',
        blank=True,
        related_name='rainfall_reset_profiles',
        verbose_name='Trạm có cảm biến mưa (DI1) cần reset lúc 0h',
    )

    # ── Tự động reset ESP theo chu kỳ ───────────────────
    AUTO_RESET_30MIN = 30
    AUTO_RESET_1H    = 60
    AUTO_RESET_2H    = 120
    AUTO_RESET_3H    = 180
    AUTO_RESET_4H    = 240
    AUTO_RESET_5H    = 300
    AUTO_RESET_6H    = 360

    AUTO_RESET_INTERVAL_CHOICES = [
        (AUTO_RESET_30MIN, '30 phút'),
        (AUTO_RESET_1H,    '1 giờ'),
        (AUTO_RESET_2H,    '2 giờ'),
        (AUTO_RESET_3H,    '3 giờ'),
        (AUTO_RESET_4H,    '4 giờ'),
        (AUTO_RESET_5H,    '5 giờ'),
        (AUTO_RESET_6H,    '6 giờ'),
    ]

    auto_reset_stations = models.ManyToManyField(
        'station.Station',
        blank=True,
        related_name='auto_reset_profiles',
        verbose_name='Trạm tự động reset ESP theo chu kỳ',
    )
    auto_reset_interval_minutes = models.IntegerField(
        verbose_name='Chu kỳ tự động reset ESP',
        choices=AUTO_RESET_INTERVAL_CHOICES,
        default=AUTO_RESET_1H,
    )

    # ── Thông số kỹ thuật nhà máy thủy điện ─────────────
    nwl = models.DecimalField(
        max_digits=8, decimal_places=3,
        null=True, blank=True,
        verbose_name='NWL — Mực nước dâng bình thường (m)',
    )
    dwl = models.DecimalField(
        max_digits=8, decimal_places=3,
        null=True, blank=True,
        verbose_name='DWL — Mực nước chết (m)',
    )
    dfwl = models.DecimalField(
        max_digits=8, decimal_places=3,
        null=True, blank=True,
        verbose_name='DFWL — Mực nước lũ thiết kế (m)',
    )
    z_dam_crest = models.DecimalField(
        max_digits=8, decimal_places=3,
        null=True, blank=True,
        verbose_name='Cao trình đỉnh đập (m)',
    )
    z_tailwater = models.DecimalField(
        max_digits=8, decimal_places=3,
        null=True, blank=True,
        verbose_name='Mực nước hạ lưu thiết kế (m)',
        help_text='Tính cột nước phát điện: H = Z_TL - Z_HL',
    )
    turbine_count = models.PositiveSmallIntegerField(
        default=2,
        verbose_name='Số tổ máy',
    )
    q_max_total = models.DecimalField(
        max_digits=8, decimal_places=3,
        null=True, blank=True,
        verbose_name='Q_max tổng tua-bin (m³/s)',
    )
    p_rated = models.DecimalField(
        max_digits=7, decimal_places=2,
        null=True, blank=True,
        verbose_name='Công suất định mức (MW)',
    )
    p_overload = models.DecimalField(
        max_digits=7, decimal_places=2,
        null=True, blank=True,
        verbose_name='Công suất vượt tải tối đa (MW)',
        help_text='Thường = P_rated × hệ số vượt tải (VD: 1.1)',
    )
    turbine_eta = models.DecimalField(
        max_digits=5, decimal_places=4,
        default='0.9000',
        verbose_name='Hiệu suất tua-bin η',
    )
    q_spill_design = models.DecimalField(
        max_digits=8, decimal_places=3,
        null=True, blank=True,
        verbose_name='Lưu lượng xả đập thiết kế (m³/s)',
    )
    watershed_area_km2 = models.DecimalField(
        max_digits=10, decimal_places=3,
        null=True, blank=True,
        verbose_name='Diện tích lưu vực (km²)',
        help_text='Chuyển mưa (mm/h) → Q_runoff (m³/s)',
    )
    curve_number = models.DecimalField(
        max_digits=5, decimal_places=2,
        null=True, blank=True,
        verbose_name='Curve Number (CN) — SCS-CN',
        help_text='Tra bảng theo loại đất/thảm phủ lưu vực (40–98)',
    )

    class Meta:
        verbose_name = 'Cấu hình site'
        verbose_name_plural = 'Cấu hình site'

    def __str__(self):
        return f'{self.site.name}'

    @staticmethod
    def get_default_station():
        """Lấy thủy điện mặc định từ SITE_ID hiện tại."""
        from django.conf import settings
        try:
            site = Site.objects.get(pk=settings.SITE_ID)
            return site.profile.default_station
        except (Site.DoesNotExist, SiteProfile.DoesNotExist):
            return None

    def q_from_power(self, power_mw: float, z_tl: float = None) -> float:
        """Q (m³/s) từ công suất P (MW). z_tl: mực nước thực tế, mặc định dùng NWL."""
        h = float(z_tl or self.nwl or 0) - float(self.z_tailwater or 0)
        if h <= 0 or not self.turbine_eta:
            return 0.0
        return power_mw * 1000 / (9.81 * float(self.turbine_eta) * h)

    def power_from_q(self, q_m3s: float, z_tl: float = None) -> float:
        """P (MW) từ lưu lượng Q (m³/s)."""
        h = float(z_tl or self.nwl or 0) - float(self.z_tailwater or 0)
        if h <= 0 or not self.turbine_eta:
            return 0.0
        return q_m3s * 9.81 * float(self.turbine_eta) * h / 1000
