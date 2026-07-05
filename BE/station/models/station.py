import random
import string

from django.db import models
from django.utils import timezone


def generate_device_id(length=10):
    alphabet = string.ascii_uppercase + string.digits
    return "".join(random.choices(alphabet, k=length))


class Station(models.Model):
    STATION_STATUS_ONLINE = "online"
    STATION_STATUS_OFFLINE = "offline"
    STATION_STATUS_MAINTENANCE = "maintenance"

    STATION_STATUS_CHOICES = [
        (STATION_STATUS_ONLINE, "Online"),
        (STATION_STATUS_OFFLINE, "Offline"),
        (STATION_STATUS_MAINTENANCE, "Bảo trì"),
    ]

    PROVINCE_CHOICES = [
        ("HN", "TP Hà Nội"),
        ("HUE", "TP Huế"),
        ("QNI", "Quảng Ninh"),
        ("CBG", "Cao Bằng"),
        ("LSN", "Lạng Sơn"),
        ("LCH", "Lai Châu"),
        ("DBN", "Điện Biên"),
        ("SLA", "Sơn La"),
        ("THA", "Thanh Hóa"),
        ("NAN", "Nghệ An"),
        ("HTI", "Hà Tĩnh"),
        ("TQG", "Tuyên Quang (sáp nhập Hà Giang)"),
        ("LCA", "Lào Cai (sáp nhập Yên Bái)"),
        ("TNG", "Thái Nguyên (sáp nhập Bắc Kạn)"),
        ("PTH", "Phú Thọ (sáp nhập Hòa Bình, Vĩnh Phúc)"),
        ("BNI", "Bắc Ninh (sáp nhập Bắc Giang)"),
        ("HYE", "Hưng Yên (sáp nhập Thái Bình)"),
        ("HPG", "TP Hải Phòng (sáp nhập Hải Dương)"),
        ("NBI", "Ninh Bình (sáp nhập Hà Nam, Nam Định)"),
        ("QTR", "Quảng Trị (sáp nhập Quảng Bình)"),
        ("DNG", "TP Đà Nẵng (sáp nhập Quảng Nam)"),
        ("QNG", "Quảng Ngãi (sáp nhập Kon Tum)"),
        ("GLA", "Gia Lai (sáp nhập Bình Định)"),
        ("KHH", "Khánh Hòa (sáp nhập Ninh Thuận)"),
        ("LDO", "Lâm Đồng (sáp nhập Đắk Nông, Bình Thuận)"),
        ("DLK", "Đắk Lắk (sáp nhập Phú Yên)"),
        ("HCM", "TPHCM (sáp nhập BR-VT, Bình Dương)"),
        ("DNA", "Đồng Nai (sáp nhập Bình Phước)"),
        ("TNI", "Tây Ninh (sáp nhập Long An)"),
        ("CTH", "TP Cần Thơ (sáp nhập Sóc Trăng, Hậu Giang)"),
        ("VLO", "Vĩnh Long (sáp nhập Bến Tre, Trà Vinh)"),
        ("DTP", "Đồng Tháp (sáp nhập Tiền Giang)"),
        ("CMA", "Cà Mau (sáp nhập Bạc Liêu)"),
        ("AGI", "An Giang (sáp nhập Kiên Giang)"),
    ]

    device_id = models.CharField(max_length=10, unique=True, blank=True)
    province_code = models.CharField(max_length=20, choices=PROVINCE_CHOICES)
    plant_code = models.CharField(max_length=100)
    name = models.CharField(max_length=255)
    longitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    station_status = models.CharField(
        max_length=20,
        choices=STATION_STATUS_CHOICES,
        default=STATION_STATUS_OFFLINE,
    )
    last_seen_at = models.DateTimeField(null=True, blank=True)
    mqtt_password = models.CharField(
        "MQTT Password", max_length=64, blank=True, default="",
        help_text="Password MQTT trên broker (tự sinh khi tạo trạm)",
    )
    is_active = models.BooleanField(default=True)
    debug_mode = models.BooleanField(
        "Chế độ debug",
        default=False,
        help_text="Bật = đẩy dữ liệu realtime liên tục (không theo chu kỳ)",
    )

    # ── Cấu hình mạng của thiết bị (sync từ firmware qua status topic) ──
    device_wifi_ssid = models.CharField(
        "WiFi SSID", max_length=64, blank=True, default="",
        help_text="SSID WiFi thiết bị đang dùng (do firmware báo lên)",
    )
    device_wifi_password = models.CharField(
        "WiFi Password", max_length=128, blank=True, default="",
        help_text="Mật khẩu WiFi thiết bị đang dùng (do firmware báo lên)",
    )
    device_mqtt_host = models.CharField(
        "MQTT Host", max_length=128, blank=True, default="",
        help_text="MQTT broker host thiết bị đang dùng (do firmware báo lên)",
    )
    device_mqtt_port = models.PositiveIntegerField(
        "MQTT Port", null=True, blank=True,
        help_text="MQTT broker port thiết bị đang dùng",
    )
    device_firmware_version = models.CharField(
        "Firmware Version", max_length=32, blank=True, default="",
        help_text="Phiên bản firmware thiết bị (do firmware báo lên)",
    )

    # ── OTA Firmware (mỗi trạm 1 file riêng, upload ghi đè) ──
    firmware_file = models.FileField(
        "Firmware file (.bin)",
        upload_to="firmware/",
        blank=True,
        null=True,
        help_text="File firmware .bin cho trạm này (ghi đè khi upload lại)",
    )
    firmware_checksum = models.CharField(
        "Firmware SHA256", max_length=64, blank=True, default="",
        help_text="SHA256 checksum của file firmware (tự tính khi upload)",
    )
    firmware_uploaded_at = models.DateTimeField(
        "Firmware uploaded at", null=True, blank=True,
        help_text="Thời điểm upload firmware gần nhất",
    )
    ota_status = models.CharField(
        "OTA Status", max_length=20, blank=True, default="",
        help_text="Trạng thái OTA hiện tại: idle/downloading/flashing/rebooting/done/failed",
    )
    ota_progress = models.PositiveSmallIntegerField(
        "OTA Progress (%)", default=0,
        help_text="Tiến trình OTA 0-100%",
    )
    ota_message = models.CharField(
        "OTA Message", max_length=255, blank=True, default="",
        help_text="Thông báo OTA gần nhất từ device",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def save(self, *args, **kwargs):
        if not self.device_id:
            while True:
                candidate = generate_device_id(10)
                if not Station.objects.filter(device_id=candidate).exists():
                    self.device_id = candidate
                    break
        if not self.mqtt_password:
            from mqtt_service.device_manager import _generate_device_password
            self.mqtt_password = _generate_device_password()
        self.is_active = True
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.device_id} - {self.name}"

    @property
    def is_online(self):
        """True nếu last_seen_at trong vòng 5 phút."""
        if not self.last_seen_at:
            return False
        return (timezone.now() - self.last_seen_at).total_seconds() < 300
