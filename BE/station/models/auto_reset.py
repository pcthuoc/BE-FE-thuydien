from django.db import models
from django.utils import timezone


class StationAutoReset(models.Model):
    """
    Cấu hình tự động reset ESP cho từng trạm theo chu kỳ.

    Flow:
        1. Engineer chọn trạm + chu kỳ (30p / 1h / 2h … 6h) trên trang Cài đặt dự án.
        2. Task auto_reset_stations (Celery Beat, mỗi 30 phút) kiểm tra:
           - Nếu now - last_sent_at >= interval_minutes → gửi lệnh {"cmd": "reset"} qua MQTT.
           - Cập nhật last_sent_at = now.
    """

    INTERVAL_30MIN  = 30
    INTERVAL_1H     = 60
    INTERVAL_2H     = 120
    INTERVAL_3H     = 180
    INTERVAL_4H     = 240
    INTERVAL_5H     = 300
    INTERVAL_6H     = 360

    INTERVAL_CHOICES = [
        (INTERVAL_30MIN, "30 phút"),
        (INTERVAL_1H,    "1 giờ"),
        (INTERVAL_2H,    "2 giờ"),
        (INTERVAL_3H,    "3 giờ"),
        (INTERVAL_4H,    "4 giờ"),
        (INTERVAL_5H,    "5 giờ"),
        (INTERVAL_6H,    "6 giờ"),
    ]

    station = models.OneToOneField(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="auto_reset_config",
        verbose_name="Trạm",
    )
    interval_minutes = models.IntegerField(
        verbose_name="Chu kỳ reset",
        choices=INTERVAL_CHOICES,
        default=INTERVAL_1H,
    )
    is_enabled = models.BooleanField(
        verbose_name="Kích hoạt",
        default=True,
    )
    last_sent_at = models.DateTimeField(
        verbose_name="Lần reset gần nhất",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["station"]
        verbose_name = "Cấu hình tự động reset trạm"
        verbose_name_plural = "Cấu hình tự động reset trạm"

    def __str__(self):
        return (
            f"{self.station.device_id} — mỗi {self.get_interval_minutes_display()}"
            f" ({'ON' if self.is_enabled else 'OFF'})"
        )
