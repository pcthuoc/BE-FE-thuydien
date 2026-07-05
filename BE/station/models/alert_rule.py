from django.conf import settings
from django.db import models


class AlertRule(models.Model):
    """
    Quy tắc cảnh báo ngưỡng.

    Nguồn dữ liệu là 1 trong 2 loại:
      - 'sensor'  → StationSensor   (giá trị thô, cập nhật qua MQTT)
      - 'calc'    → CalculatedValue (giá trị tính toán, cập nhật sau mỗi lần engine chạy)

    Khi giá trị mới thoả điều kiện (condition, threshold) → tạo Notification.
    Redis được dùng để chặn spam: mỗi rule có cooldown_minutes sau khi kích hoạt.
    """

    SOURCE_SENSOR = "sensor"
    SOURCE_CALC = "calc"
    SOURCE_CHOICES = [
        (SOURCE_SENSOR, "Sensor (giá trị thô)"),
        (SOURCE_CALC, "Giá trị tính toán"),
    ]

    COND_GT = ">"
    COND_LT = "<"
    COND_GTE = ">="
    COND_LTE = "<="
    COND_EQ = "="
    CONDITION_CHOICES = [
        (COND_GT, "Lớn hơn (>)"),
        (COND_LT, "Nhỏ hơn (<)"),
        (COND_GTE, "Lớn hơn hoặc bằng (≥)"),
        (COND_LTE, "Nhỏ hơn hoặc bằng (≤)"),
        (COND_EQ, "Bằng (=)"),
    ]

    LEVEL_INFO = "info"
    LEVEL_WARNING = "warning"
    LEVEL_DANGER = "danger"
    LEVEL_CHOICES = [
        (LEVEL_INFO, "Thông tin"),
        (LEVEL_WARNING, "Cảnh báo"),
        (LEVEL_DANGER, "Nghiêm trọng"),
    ]

    # ── Thông tin rule ─────────────────────────────────────
    name = models.CharField("Tên quy tắc", max_length=200)

    # ── Nguồn dữ liệu ──────────────────────────────────────
    source_type = models.CharField(
        "Loại nguồn", max_length=10, choices=SOURCE_CHOICES,
    )
    source_sensor = models.ForeignKey(
        "station.StationSensor",
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name="alert_rules",
        verbose_name="Sensor nguồn",
        help_text="Điền nếu source_type = 'sensor'",
    )
    source_calculated = models.ForeignKey(
        "station.CalculatedValue",
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name="alert_rules",
        verbose_name="Giá trị tính toán nguồn",
        help_text="Điền nếu source_type = 'calc'",
    )

    # ── Điều kiện ──────────────────────────────────────────
    condition = models.CharField(
        "Điều kiện", max_length=2, choices=CONDITION_CHOICES,
    )
    threshold = models.DecimalField(
        "Giá trị ngưỡng", max_digits=20, decimal_places=6,
    )

    # ── Nội dung cảnh báo ──────────────────────────────────
    level = models.CharField(
        "Mức độ", max_length=10, choices=LEVEL_CHOICES, default=LEVEL_WARNING,
    )
    message = models.TextField("Nội dung cảnh báo")

    # ── Chế độ kích hoạt ─────────────────────────────────────
    TRIGGER_LEVEL = "level"
    TRIGGER_EDGE  = "edge"
    TRIGGER_CHOICES = [
        (TRIGGER_LEVEL, "Mức — fire lại theo cooldown khi điều kiện vẫn đúng"),
        (TRIGGER_EDGE,  "Cạnh — chỉ fire 1 lần khi trạng thái thay đổi"),
    ]

    trigger_mode = models.CharField(
        "Chế độ kích hoạt", max_length=10,
        choices=TRIGGER_CHOICES, default=TRIGGER_LEVEL,
        help_text=(
            "Mức: fire mỗi cooldown khi điều kiện đúng. "
            "Cạnh: chỉ fire 1 lần lúc điều kiện chuyển False→True (bật/tắt thiết bị)."
        ),
    )
    notify_recovery = models.BooleanField(
        "Thông báo phục hồi", default=False,
        help_text="(Chế độ Cạnh) Gửi thêm thông báo khi điều kiện trở về bình thường.",
    )

    # ── Chống spam ─────────────────────────────────────────
    cooldown_minutes = models.PositiveIntegerField(
        "Cooldown (phút)", default=5,
        help_text="(Chế độ Mức) Sau khi fire, không fire lại trong khoảng này.",
    )

    # ── Trạng thái nội bộ ──────────────────────────────────
    last_state = models.BooleanField(
        null=True, blank=True,
        help_text="True=điều kiện đang đúng, False=đang sai, None=chưa đánh giá lần nào.",
    )
    last_fired_at = models.DateTimeField(
        null=True, blank=True,
        help_text="Lần fire gần nhất (dùng để tính cooldown chế độ Mức).",
    )

    # ── Trạng thái ─────────────────────────────────────────
    is_active = models.BooleanField("Kích hoạt", default=True)

    # ── Audit ──────────────────────────────────────────────
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="alert_rules",
        verbose_name="Người tạo",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Quy tắc cảnh báo"
        verbose_name_plural = "Quy tắc cảnh báo"

    def __str__(self):
        source_label = (
            str(self.source_sensor) if self.source_type == self.SOURCE_SENSOR
            else str(self.source_calculated)
        )
        return f"{self.name} [{source_label} {self.condition} {self.threshold}]"

    def get_station(self):
        """Trả về Station liên quan (dùng khi tạo Notification)."""
        if self.source_type == self.SOURCE_SENSOR and self.source_sensor_id:
            return self.source_sensor.station
        if self.source_type == self.SOURCE_CALC and self.source_calculated_id:
            return self.source_calculated.get_source_station()
        return None

    def redis_cooldown_key(self):
        return f"alert_cooldown:{self.pk}"
