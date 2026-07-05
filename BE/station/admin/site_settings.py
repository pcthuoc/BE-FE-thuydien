from django.contrib import admin
from django.contrib.sites.admin import SiteAdmin
from django.contrib.sites.models import Site
from station.models.site_settings import SiteProfile


class SiteProfileInline(admin.StackedInline):
    model = SiteProfile
    can_delete = False
    verbose_name_plural = 'Cấu hình'
    fields = (
        'default_station',
        'delta_t_seconds',
        'moving_avg_points',
        'negative_flow_handling',
    )


class CustomSiteAdmin(SiteAdmin):
    inlines = [SiteProfileInline]


admin.site.unregister(Site)
admin.site.register(Site, CustomSiteAdmin)
