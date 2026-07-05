from django.contrib import admin

from station.models.notification import Notification, NotificationRead


class NotificationReadInline(admin.TabularInline):
    model = NotificationRead
    extra = 0
    readonly_fields = ("user", "read_at")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "station", "created_at")
    list_filter = ("level", "created_at")
    search_fields = ("title", "message")
    inlines = [NotificationReadInline]
