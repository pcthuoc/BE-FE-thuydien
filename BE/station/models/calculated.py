from django.db import models

from .interpolation import CALC_METHOD_CHOICES
from .reading import SensorReading


class StationSensor(models.Model):
    """Tham chiếu sensor thống nhất — liên kết trạm + kênh cụ thể."""

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="station_sensors",
    )
    channel_type = models.CharField(
        max_length=10,
        choices=SensorReading.CHANNEL_TYPE_CHOICES,
    )
    channel_code = models.CharField(max_length=50, help_text="A1..A8, E1, slave_id:register...")
    sensor_code = models.CharField(max_length=50, help_text="Mã hiển thị ngắn, VD: Z_TL, P_H1")
    name = models.CharField(max_length=200, help_text="Tên đầy đủ, VD: Mực nước thượng lưu")
    unit = models.CharField(max_length=50, blank=True, default="")

    # ── Snapshot giá trị mới nhất — cập nhật khi MQTT gửi lên ──
    last_raw_value = models.DecimalField(
        "Raw mới nhất", max_digits=20, decimal_places=6, null=True, blank=True,
    )
    last_real_value = models.DecimalField(
        "Real mới nhất", max_digits=20, decimal_places=6, null=True, blank=True,
    )
    last_measured_at = models.DateTimeField("Thời điểm đo mới nhất", null=True, blank=True)

    class Meta:
        unique_together = ("station", "channel_type", "channel_code")
        ordering = ["station", "sensor_code"]

    def __str__(self):
        return f"{self.station.device_id} - {self.sensor_code} ({self.name})"


CALC_GROUP_CHOICES = [
    ("", "Mặc định"),
    ("rainfall", "Mưa"),
]


class CalculatedValue(models.Model):
    """Cấu hình giá trị tính toán — fix cứng danh sách, cấu hình nguồn sensor."""

    code = models.CharField(max_length=50, unique=True, help_text="Mã giá trị, VD: Q_vao, Q_H1, V")
    name = models.CharField(max_length=200, help_text="Tên hiển thị")
    unit = models.CharField(max_length=50, default="m³/s")

    # Nhóm tính toán (ASCII code — tránh vấn đề Unicode với DB)
    calc_group = models.CharField(
        max_length=50, blank=True, default="",
        choices=CALC_GROUP_CHOICES,
        help_text="Nhóm tính toán: 'rainfall' cho CV mưa, trống cho mặc định",
    )

    # Nhóm hiển thị
    display_group = models.CharField(max_length=100, blank=True, default="")
    display_order = models.IntegerField(default=0)

    # Phương pháp tính
    calc_method = models.CharField(max_length=20, choices=CALC_METHOD_CHOICES)

    # Nguồn sensor
    source_sensor = models.ForeignKey(
        StationSensor, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="calculated_values",
    )
    secondary_sensor = models.ForeignKey(
        StationSensor, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="calculated_values_secondary",
    )

    # Bảng nội suy
    interpolation_table = models.ForeignKey(
        "station.InterpolationTable", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="calculated_values",
    )

    # Nguồn là CalculatedValue khác (dùng cho formula, moving_avg, balance)
    source_calculated = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="dependent_as_source",
        help_text="CalculatedValue làm đầu vào thứ nhất (thay thế source_sensor)",
    )
    secondary_calculated = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="dependent_as_secondary",
        help_text="CalculatedValue làm đầu vào thứ hai (thay thế secondary_sensor)",
    )

    # Công thức
    formula = models.CharField(max_length=500, blank=True, default="")

    # Hiển thị
    color = models.CharField(max_length=20, default="primary")

    # ── Giá trị tức thời (latest snapshot) ─────────────
    latest_value = models.DecimalField(
        verbose_name='Giá trị mới nhất',
        max_digits=20, decimal_places=6,
        null=True, blank=True,
    )
    latest_measured_at = models.DateTimeField(
        verbose_name='Thời điểm đo mới nhất',
        null=True, blank=True,
    )

    is_turbine = models.BooleanField(
        default=False,
        help_text="Đánh dấu đây là tổ máy phát điện — dùng để chọn trong lịch vận hành",
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_group", "display_order", "code"]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def get_source_station(self):
        return self.source_sensor.station if self.source_sensor else None


class CalculatedReading(models.Model):
    """Lịch sử giá trị đã tính toán"""
    calculated_value = models.ForeignKey(
        CalculatedValue, on_delete=models.CASCADE, related_name="readings"
    )
    measured_at = models.DateTimeField(db_index=True)

    input_value_1 = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True)
    input_value_2 = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True)
    result_value = models.DecimalField(max_digits=20, decimal_places=6)

    # Snapshot cấu hình tại thời điểm tính
    calc_method_snapshot = models.CharField(max_length=20)
    table_version_snapshot = models.CharField(max_length=100, blank=True, default="")
    formula_snapshot = models.CharField(max_length=500, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-measured_at"]
        indexes = [
            models.Index(fields=["calculated_value", "-measured_at"]),
        ]

    def __str__(self):
        return f"{self.calculated_value.code}: {self.result_value} @ {self.measured_at}"
