from django.apps import AppConfig


class StationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'station'

    def ready(self):
        import station.signals  # noqa: F401  — đăng ký signals invalidate Redis cache

        # Đồng bộ lịch run-calculation-engine theo SiteProfile khi app khởi động
        # (kể cả worker restart hay deploy mới)
        self._sync_engine_schedule_on_startup()

        # Đồng bộ PeriodicTask cho tất cả DataTransmission active
        self._sync_transmission_schedules_on_startup()

    @staticmethod
    def _sync_engine_schedule_on_startup():
        from django.db import connection
        try:
            # Đảm bảo DB đã migrate (bảng tồn tại) trước khi query
            table_names = connection.introspection.table_names()
            if "station_siteprofile" not in table_names:
                return
            from django.contrib.sites.models import Site
            from django.conf import settings
            from station.models.site_settings import SiteProfile
            from station.signals import sync_engine_beat_schedule

            site = Site.objects.get(pk=settings.SITE_ID)
            profile = SiteProfile.objects.get(site=site)
            sync_engine_beat_schedule(profile.calc_interval_minutes)
        except Exception:
            pass  # DB chưa sẵn sàng (migration, test) — bỏ qua

    @staticmethod
    def _sync_transmission_schedules_on_startup():
        """Tạo/cập nhật PeriodicTask cho tất cả DataTransmission khi app khởi động."""
        from django.db import connection
        try:
            table_names = connection.introspection.table_names()
            if "station_datatransmission" not in table_names:
                return
            if "django_celery_beat_periodictask" not in table_names:
                return
            from station.models.data_transmission import DataTransmission
            from station.signals import sync_transmission_beat_schedule
            for trans in DataTransmission.objects.all():
                sync_transmission_beat_schedule(trans)
        except Exception:
            pass  # DB chưa sẵn sàng — bỏ qua
