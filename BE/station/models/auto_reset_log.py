from django.db import models
from django.utils import timezone


class AutoResetLog(models.Model):
    """
    Ghi lại mỗi lần gửi lệnh reset ESP (tự động hoặc thủ công).
    Dùng để hiển thị "reset lần cuối lúc ..." trên UI.
    """

    SOURCE_AUTO   = "auto"
    SOURCE_MANUAL = "manual"
    SOURCE_CHOICES = [
        (SOURCE_AUTO,   "Tự động"),
        (SOURCE_MANUAL, "Thủ công"),
    ]

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="auto_reset_logs",
    )
    sent_at = models.DateTimeField(default=timezone.now)
    source  = models.CharField(max_length=10, choices=SOURCE_CHOICES, default=SOURCE_AUTO)
    success = models.BooleanField(default=False)

    class Meta:
        ordering = ["-sent_at"]
        verbose_name = "Log auto-reset ESP"
        verbose_name_plural = "Log auto-reset ESP"

    def __str__(self):
        return f"{self.station.device_id} | {self.sent_at:%H:%M %d/%m/%Y} | {self.source}"
