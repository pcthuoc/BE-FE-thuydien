import uuid

from django.db import models
from django.utils import timezone


class RainfallResetLog(models.Model):
    """
    Theo dõi trạng thái lệnh reset DI1 lúc 0h cho từng trạm.

    Flow:
        1. Task reset_rainfall_sensors tạo bản ghi status='pending' + gửi MQTT cmd
        2. Firmware nhận lệnh → reset DI1 → gửi ack lên station/{id}/ack
        3. listener._handle_ack() cập nhật status='acked'
        4. Task retry_rainfall_reset kiểm tra các bản ghi 'pending' đã quá 60s → gửi lại
    """

    STATUS_PENDING = "pending"
    STATUS_ACKED   = "acked"
    STATUS_FAILED  = "failed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Đang chờ"),
        (STATUS_ACKED,   "Đã xác nhận"),
        (STATUS_FAILED,  "Thất bại"),
    ]

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="rainfall_reset_logs",
    )
    cmd_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        help_text="ID gắn trong payload cmd để firmware ack lại chính xác",
    )
    reset_date = models.DateField(
        help_text="Ngày reset (0h ngày đó)",
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    sent_at = models.DateTimeField(default=timezone.now)
    acked_at = models.DateTimeField(null=True, blank=True)
    retry_count = models.PositiveSmallIntegerField(default=0)

    class Meta:
        unique_together = ("station", "reset_date")
        ordering = ["-reset_date", "station"]
        verbose_name = "Log reset cảm biến mưa"
        verbose_name_plural = "Log reset cảm biến mưa"

    def __str__(self):
        return f"{self.station.device_id} | {self.reset_date} | {self.status}"
