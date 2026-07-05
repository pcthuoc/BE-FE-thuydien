from django.db import models


class SensorReading(models.Model):
    """Dữ liệu đo time-series — bảng thống nhất cho mọi loại kênh."""

    # ── Loại kênh ───────────────────────────────────────
    CHANNEL_TYPE_ANALOG = "analog"
    CHANNEL_TYPE_ENCODER = "encoder"
    CHANNEL_TYPE_DI = "di"
    CHANNEL_TYPE_RS485_1 = "rs485_1"
    CHANNEL_TYPE_RS485_2 = "rs485_2"
    CHANNEL_TYPE_TCP = "tcp"
    CHANNEL_TYPE_IEC62056 = "iec62056"

    CHANNEL_TYPE_CHOICES = [
        (CHANNEL_TYPE_ANALOG, "Analog"),
        (CHANNEL_TYPE_ENCODER, "Encoder"),
        (CHANNEL_TYPE_DI, "Digital Input"),
        (CHANNEL_TYPE_RS485_1, "RS485 Bus 1"),
        (CHANNEL_TYPE_RS485_2, "RS485 Bus 2"),
        (CHANNEL_TYPE_TCP, "Modbus TCP"),
        (CHANNEL_TYPE_IEC62056, "IEC 62056"),
    ]

    # ── Kiểu nhập dữ liệu ──────────────────────────────
    INGEST_REALTIME = "realtime"
    INGEST_BACKFILL = "backfill"

    INGEST_TYPE_CHOICES = [
        (INGEST_REALTIME, "Thời gian thực"),
        (INGEST_BACKFILL, "Bù dữ liệu"),
    ]

    # ── Trạm & kênh ────────────────────────────────────
    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="readings",
    )
    channel_type = models.CharField(
        "Loại kênh",
        max_length=10,
        choices=CHANNEL_TYPE_CHOICES,
    )
    channel_code = models.CharField(
        "Mã kênh",
        max_length=50,
        help_text="A1..A8, E1, E2, DI1, hoặc V1..Vn cho kênh động (rs485/tcp/iec)",
    )
    config_id = models.PositiveIntegerField(
        "ID cấu hình",
        null=True,
        blank=True,
        help_text="PK của bản ghi config tương ứng",
    )

    # ── Giá trị ─────────────────────────────────────────
    raw_value = models.DecimalField(
        "Giá trị thô",
        max_digits=18,
        decimal_places=6,
        null=True,
        blank=True,
    )
    real_value = models.DecimalField(
        "Giá trị thực",
        max_digits=18,
        decimal_places=6,
        null=True,
        blank=True,
    )

    # ── Thời gian ───────────────────────────────────────
    measured_at = models.DateTimeField(
        "Thời điểm đo",
        help_text="Timestamp từ thiết bị (hardware clock)",
    )
    received_at = models.DateTimeField(
        "Thời điểm nhận",
        auto_now_add=True,
        help_text="Timestamp server nhận được",
    )

    # ── Metadata ────────────────────────────────────────
    batch_id = models.UUIDField(
        "Phiên gửi",
        null=True,
        blank=True,
        db_index=True,
        help_text="UUID chung cho tất cả kênh trong 1 lần publish MQTT",
    )
    ingest_type = models.CharField(
        "Kiểu nhập",
        max_length=10,
        choices=INGEST_TYPE_CHOICES,
        default=INGEST_REALTIME,
    )
    delay_seconds = models.IntegerField(
        "Độ trễ (giây)",
        null=True,
        blank=True,
        help_text="received_at − measured_at (tính bởi app)",
    )
    is_late = models.BooleanField(
        "Dữ liệu trễ",
        default=False,
    )
    source_clock_ok = models.BooleanField(
        "Đồng hồ nguồn OK",
        default=True,
    )

    class Meta:
        ordering = ["-measured_at"]
        indexes = [
            models.Index(
                fields=["station", "channel_type", "channel_code", "measured_at"],
                name="idx_reading_ch_time",
            ),
            models.Index(
                fields=["station", "measured_at"],
                name="idx_reading_station_time",
            ),
        ]
        verbose_name = "Dữ liệu đo"
        verbose_name_plural = "Dữ liệu đo"

    def __str__(self):
        return (
            f"{self.station.device_id} {self.channel_type}:{self.channel_code} "
            f"@ {self.measured_at:%Y-%m-%d %H:%M:%S}"
        )
