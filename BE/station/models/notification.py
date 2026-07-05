from django.conf import settings
from django.db import models


class Notification(models.Model):
    """Thông báo chung — nội dung giống nhau cho tất cả user."""

    LEVEL_INFO = "info"
    LEVEL_SUCCESS = "success"
    LEVEL_WARNING = "warning"
    LEVEL_DANGER = "danger"

    LEVEL_CHOICES = [
        (LEVEL_INFO, "Thông tin"),
        (LEVEL_SUCCESS, "Thành công"),
        (LEVEL_WARNING, "Cảnh báo"),
        (LEVEL_DANGER, "Nghiêm trọng"),
    ]

    title = models.CharField("Tiêu đề", max_length=255)
    message = models.TextField("Nội dung")
    level = models.CharField(
        "Mức độ", max_length=20, choices=LEVEL_CHOICES, default=LEVEL_INFO,
    )
    station = models.ForeignKey(
        "station.Station", on_delete=models.CASCADE,
        null=True, blank=True, related_name="notifications",
        verbose_name="Trạm liên quan",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Thông báo"
        verbose_name_plural = "Thông báo"

    def __str__(self):
        return f"[{self.get_level_display()}] {self.title}"


class NotificationRead(models.Model):
    """Trạng thái đã xem — theo từng user."""

    notification = models.ForeignKey(
        Notification, on_delete=models.CASCADE, related_name="reads",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_reads",
    )
    read_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("notification", "user")
        verbose_name = "Đã đọc"
        verbose_name_plural = "Đã đọc"

    def __str__(self):
        return f"{self.user} read {self.notification_id}"
