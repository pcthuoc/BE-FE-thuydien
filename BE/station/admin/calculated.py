from django.contrib import admin
from django.utils.html import format_html

from station.models import StationSensor, CalculatedValue, CalculatedReading


# Map channel_type → related_name trên Station để tra config chứa is_active
_CHANNEL_TYPE_TO_RELATED = {
    "analog":   "analog_channels",
    "encoder":  "encoder_channels",
    "di":       "digital_inputs",
    "rs485_1":  "rs485_bus1_sensors",
    "rs485_2":  "rs485_bus2_sensors",
    "tcp":      "modbus_tcp_sensors",
    "iec62056": "iec62056_sensors",
}


def _resolve_active(obj: "StationSensor"):
    """Tra is_active từ config gốc; trả về True/False/None (None = không tìm thấy)."""
    rel = _CHANNEL_TYPE_TO_RELATED.get(obj.channel_type)
    if not rel:
        return None
    cfg = getattr(obj.station, rel).filter(channel_code=obj.channel_code).first()
    if cfg is None:
        return None
    return bool(getattr(cfg, "is_active", False))


@admin.register(StationSensor)
class StationSensorAdmin(admin.ModelAdmin):
    list_display = (
        "station", "sensor_code", "name",
        "channel_type", "channel_code", "unit",
        "is_active_display",
    )
    list_filter = ("station", "channel_type")
    search_fields = ("sensor_code", "name")
    readonly_fields = ("is_active_display",)

    fieldsets = (
        (None, {
            "fields": (
                "station", "channel_type", "channel_code",
                "sensor_code", "name", "unit",
                "is_active_display",
            ),
        }),
        ("Snapshot mới nhất", {
            "fields": ("last_raw_value", "last_real_value", "last_measured_at"),
        }),
    )

    def is_active_display(self, obj):
        active = _resolve_active(obj)
        if active is None:
            return format_html(
                '<span style="color:#9ca3af;">— (không tra được config)</span>'
            )
        if active:
            return format_html(
                '<span style="color:#059669; font-weight:600;">'
                '<i class="fas fa-check-circle"></i> Active</span>'
            )
        return format_html(
            '<span style="color:#dc2626; font-weight:600;">'
            '<i class="fas fa-times-circle"></i> Inactive</span>'
        )
    is_active_display.short_description = "Trạng thái"
    is_active_display.admin_order_field = "channel_type"


@admin.register(CalculatedValue)
class CalculatedValueAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "unit", "calc_group", "display_group", "calc_method", "is_active")
    list_filter = ("calc_group", "display_group", "calc_method", "is_active")
    search_fields = ("code", "name")
    readonly_fields = ("created_at", "updated_at")


@admin.register(CalculatedReading)
class CalculatedReadingAdmin(admin.ModelAdmin):
    list_display = ("calculated_value", "measured_at", "result_value", "calc_method_snapshot")
    list_filter = ("calculated_value__code",)
    readonly_fields = ("created_at",)
