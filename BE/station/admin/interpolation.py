from django.contrib import admin

from station.models import InterpolationTable, InterpolationRow


class InterpolationRowInline(admin.TabularInline):
    model = InterpolationRow
    extra = 0
    fields = ("x_value", "y_value", "z_value")


@admin.register(InterpolationTable)
class InterpolationTableAdmin(admin.ModelAdmin):
    list_display = ("table_type", "version", "name", "valid_from", "valid_to", "is_active", "updated_at")
    list_filter = ("table_type", "is_active")
    search_fields = ("version", "name")
    readonly_fields = ("created_at", "updated_at")
    inlines = [InterpolationRowInline]


@admin.register(InterpolationRow)
class InterpolationRowAdmin(admin.ModelAdmin):
    list_display = ("table", "x_value", "y_value", "z_value")
    list_filter = ("table__table_type",)
    search_fields = ("table__version",)
