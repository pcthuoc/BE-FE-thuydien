from django.contrib import admin

from station.models import Station


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = (
        "device_id",
        "name",
        "province_code",
        "plant_code",
        "last_seen_at",
        "updated_at",
    )
    list_filter = ("province_code",)
    search_fields = ("device_id", "name", "plant_code")
    readonly_fields = ("device_id", "created_at", "updated_at")
