from django.core.validators import MaxValueValidator
from django.db import models
from django.db.models import Max


# ── Abstract base: trường chung cho mọi loại sensor ──────────────

class AbstractSensorConfig(models.Model):
    """Trường cấu hình chung: đơn vị, chế độ tính, hệ số."""

    CALC_MODE_WEIGHT = "weight"
    CALC_MODE_INTERPOLATION = "interpolation_2point"

    CALC_MODE_CHOICES = [
        (CALC_MODE_WEIGHT, "Hệ số (raw × weight)"),
        (CALC_MODE_INTERPOLATION, "Nội suy 2 điểm"),
    ]

    unit = models.CharField("Đơn vị", max_length=30, blank=True)
    calc_mode = models.CharField(
        "Chế độ tính",
        max_length=30,
        choices=CALC_MODE_CHOICES,
        default=CALC_MODE_WEIGHT,
    )
    weight = models.DecimalField(
        "Hệ số",
        max_digits=18,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Dùng khi calc_mode = weight",
    )
    x1 = models.DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
    y1 = models.DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
    x2 = models.DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
    y2 = models.DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
    is_active = models.BooleanField("Kích hoạt", default=False)

    class Meta:
        abstract = True


# ── Abstract Modbus: mở rộng từ AbstractSensorConfig ─────────────

class AbstractModbusSensorConfig(AbstractSensorConfig):
    """Trường chung cho các kênh giao tiếp Modbus (RS485, TCP)."""

    FUNCTION_CODE_CHOICES = [
        ("03", "03 - Read Holding Registers"),
        ("04", "04 - Read Input Registers"),
    ]

    DATA_TYPE_CHOICES = [
        ("int16", "INT16"),
        ("uint16", "UINT16"),
        ("int32", "INT32"),
        ("uint32", "UINT32"),
        ("float32", "FLOAT32"),
        ("float64", "FLOAT64"),
    ]

    REGISTER_ORDER_CHOICES = [
        ("BE",  "BE — ABCD (Big-Endian)"),
        ("LE",  "LE — DCBA (Little-Endian)"),
        ("MBE", "MBE — CDAB (Mid Big-Endian)"),
        ("MLE", "MLE — BADC (Mid Little-Endian)"),
    ]

    sensor_name = models.CharField("Tên cảm biến", max_length=100)
    slave_id = models.PositiveSmallIntegerField("Slave ID", default=1)
    register_address = models.PositiveIntegerField(
        "Địa chỉ thanh ghi (0-based offset)",
        validators=[MaxValueValidator(65535, message="Register address phải < 65536 (firmware dùng uint16)")],
        help_text="0-based offset: register đầu tiên = 0, không dùng ký hiệu 400001",
    )
    function_code = models.CharField(
        "Function Code",
        max_length=5,
        choices=FUNCTION_CODE_CHOICES,
        default="03",
    )
    data_type = models.CharField(
        "Kiểu dữ liệu",
        max_length=10,
        choices=DATA_TYPE_CHOICES,
        default="float32",
    )
    register_order = models.CharField(
        "Register Order",
        max_length=3,
        choices=REGISTER_ORDER_CHOICES,
        default="BE",
    )
    scale = models.DecimalField(
        "Hệ số scale",
        max_digits=18,
        decimal_places=6,
        null=True,
        blank=True,
    )
    poll_interval_sec = models.PositiveIntegerField(
        "Chu kỳ đọc (giây)",
        default=60,
    )

    class Meta:
        abstract = True


# ═══════════════════════════════════════════════════════════════════
# NHÓM 1: KÊNH CỐ ĐỊNH (fixed count per station)
# ═══════════════════════════════════════════════════════════════════

class AnalogChannelConfig(AbstractSensorConfig):
    """Cấu hình 8 kênh Analog (A1..A8) cho mỗi trạm."""

    CHANNEL_CHOICES = [
        ("A1", "Analog 1"),
        ("A2", "Analog 2"),
        ("A3", "Analog 3"),
        ("A4", "Analog 4"),
        ("A5", "Analog 5"),
        ("A6", "Analog 6"),
        ("A7", "Analog 7"),
        ("A8", "Analog 8"),
    ]

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="analog_channels",
    )
    channel_code = models.CharField(
        "Mã kênh",
        max_length=5,
        choices=CHANNEL_CHOICES,
    )
    display_name = models.CharField("Tên hiển thị", max_length=100, blank=True)

    class Meta:
        unique_together = ("station", "channel_code")
        ordering = ["station", "channel_code"]
        verbose_name = "Kênh Analog"
        verbose_name_plural = "Kênh Analog"

    def __str__(self):
        return f"{self.station.device_id} - {self.channel_code}"


class EncoderChannelConfig(AbstractSensorConfig):
    """Cấu hình 2 kênh Encoder (E1, E2) cho mỗi trạm."""

    CHANNEL_CHOICES = [
        ("E1", "Encoder 1"),
        ("E2", "Encoder 2"),
    ]

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="encoder_channels",
    )
    channel_code = models.CharField(
        "Mã kênh",
        max_length=5,
        choices=CHANNEL_CHOICES,
    )
    display_name = models.CharField("Tên hiển thị", max_length=100, blank=True)

    class Meta:
        unique_together = ("station", "channel_code")
        ordering = ["station", "channel_code"]
        verbose_name = "Kênh Encoder"
        verbose_name_plural = "Kênh Encoder"

    def __str__(self):
        return f"{self.station.device_id} - {self.channel_code}"


class DigitalInputConfig(AbstractSensorConfig):
    """Cấu hình 1 kênh Digital Input (DI1) cho mỗi trạm."""

    CHANNEL_CHOICES = [
        ("DI1", "Digital Input 1"),
    ]

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="digital_inputs",
    )
    channel_code = models.CharField(
        "Mã kênh",
        max_length=5,
        choices=CHANNEL_CHOICES,
    )
    display_name = models.CharField("Tên hiển thị", max_length=100, blank=True)

    class Meta:
        unique_together = ("station", "channel_code")
        ordering = ["station", "channel_code"]
        verbose_name = "Kênh Digital Input"
        verbose_name_plural = "Kênh Digital Input"

    def __str__(self):
        return f"{self.station.device_id} - {self.channel_code}"


# ═══════════════════════════════════════════════════════════════════
# NHÓM 2: KÊNH ĐỘNG (dynamic — nhiều điểm đo/trạm)
# ═══════════════════════════════════════════════════════════════════

def _next_channel_code(model_class, station):
    """Auto-assign Vn: chọn số V nhỏ nhất chưa dùng (lấp lỗ trống)."""
    from django.db.models.functions import Cast, Substr
    used = set(
        model_class.objects.filter(
            station=station,
            channel_code__startswith="V",
        ).annotate(
            num=Cast(Substr("channel_code", 2), output_field=models.IntegerField()),
        ).values_list("num", flat=True)
    )
    n = 1
    while n in used:
        n += 1
    return f"V{n}"


class RS485Bus1SensorConfig(AbstractModbusSensorConfig):
    """Cấu hình các sensor trên RS485 Bus 1."""

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="rs485_bus1_sensors",
    )
    channel_code = models.CharField(
        "Mã kênh", max_length=10, blank=True,
        help_text="Auto-assign V1, V2... khi tạo mới",
    )

    class Meta:
        unique_together = ("station", "channel_code")
        ordering = ["station", "channel_code"]
        verbose_name = "RS485 Bus 1 Sensor"
        verbose_name_plural = "RS485 Bus 1 Sensors"

    def save(self, *args, **kwargs):
        if not self.channel_code:
            self.channel_code = _next_channel_code(RS485Bus1SensorConfig, self.station)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.station.device_id} - Bus1 {self.channel_code} [{self.slave_id}:{self.register_address}] {self.sensor_name}"


class RS485Bus2SensorConfig(AbstractModbusSensorConfig):
    """Cấu hình các sensor trên RS485 Bus 2."""

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="rs485_bus2_sensors",
    )
    channel_code = models.CharField(
        "Mã kênh", max_length=10, blank=True,
        help_text="Auto-assign V1, V2... khi tạo mới",
    )

    class Meta:
        unique_together = ("station", "channel_code")
        ordering = ["station", "channel_code"]
        verbose_name = "RS485 Bus 2 Sensor"
        verbose_name_plural = "RS485 Bus 2 Sensors"

    def save(self, *args, **kwargs):
        if not self.channel_code:
            self.channel_code = _next_channel_code(RS485Bus2SensorConfig, self.station)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.station.device_id} - Bus2 {self.channel_code} [{self.slave_id}:{self.register_address}] {self.sensor_name}"


class ModbusTcpSensorConfig(AbstractModbusSensorConfig):
    """Cấu hình các sensor trên Modbus TCP."""

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="modbus_tcp_sensors",
    )
    channel_code = models.CharField(
        "Mã kênh", max_length=10, blank=True,
        help_text="Auto-assign V1, V2... khi tạo mới",
    )
    host = models.CharField("Host / IP", max_length=255)
    port = models.PositiveIntegerField("Port", default=502)
    timeout_ms = models.PositiveIntegerField("Timeout (ms)", default=3000)

    class Meta:
        unique_together = ("station", "channel_code")
        ordering = ["station", "channel_code"]
        verbose_name = "Modbus TCP Sensor"
        verbose_name_plural = "Modbus TCP Sensors"

    def save(self, *args, **kwargs):
        if not self.channel_code:
            self.channel_code = _next_channel_code(ModbusTcpSensorConfig, self.station)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.station.device_id} - TCP {self.channel_code} {self.host}:{self.port} [{self.slave_id}:{self.register_address}] {self.sensor_name}"


class IEC62056SensorConfig(AbstractSensorConfig):
    """Cấu hình sensor trên RS485 Duplex IEC62056."""

    PARITY_CHOICES = [
        ("N", "None"),
        ("E", "Even"),
        ("O", "Odd"),
    ]

    PROTOCOL_MODE_CHOICES = [
        ("A", "Mode A"),
        ("B", "Mode B"),
        ("C", "Mode C"),
    ]

    station = models.ForeignKey(
        "station.Station",
        on_delete=models.CASCADE,
        related_name="iec62056_sensors",
    )
    channel_code = models.CharField(
        "Mã kênh", max_length=10, blank=True,
        help_text="Auto-assign V1, V2... khi tạo mới",
    )
    sensor_name = models.CharField("Tên cảm biến", max_length=100)
    baudrate = models.PositiveIntegerField("Baudrate", default=9600)
    parity = models.CharField(
        "Parity",
        max_length=1,
        choices=PARITY_CHOICES,
        default="E",
    )
    stopbits = models.PositiveSmallIntegerField("Stop Bits", default=1)
    meter_address = models.CharField("Địa chỉ meter", max_length=50, blank=True)
    protocol_mode = models.CharField(
        "Protocol Mode",
        max_length=1,
        choices=PROTOCOL_MODE_CHOICES,
        default="C",
    )
    obis_code = models.CharField("OBIS Code", max_length=30)

    class Meta:
        unique_together = ("station", "channel_code")
        ordering = ["station", "channel_code"]
        verbose_name = "IEC 62056 Sensor"
        verbose_name_plural = "IEC 62056 Sensors"

    def save(self, *args, **kwargs):
        if not self.channel_code:
            self.channel_code = _next_channel_code(IEC62056SensorConfig, self.station)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.station.device_id} - IEC62056 {self.channel_code} [{self.obis_code}] {self.sensor_name}"
