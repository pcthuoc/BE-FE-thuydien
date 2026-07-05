from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("station", "0039_station_auto_reset"),
    ]

    operations = [
        # Xóa bảng StationAutoReset (thay bằng M2M trên SiteProfile)
        migrations.DeleteModel(
            name="StationAutoReset",
        ),
        # Thêm M2M auto_reset_stations vào SiteProfile
        migrations.AddField(
            model_name="siteprofile",
            name="auto_reset_stations",
            field=models.ManyToManyField(
                blank=True,
                related_name="auto_reset_profiles",
                to="station.station",
                verbose_name="Trạm tự động reset ESP theo chu kỳ",
            ),
        ),
        # Thêm auto_reset_interval_minutes vào SiteProfile
        migrations.AddField(
            model_name="siteprofile",
            name="auto_reset_interval_minutes",
            field=models.IntegerField(
                choices=[
                    (30,  "30 phút"),
                    (60,  "1 giờ"),
                    (120, "2 giờ"),
                    (180, "3 giờ"),
                    (240, "4 giờ"),
                    (300, "5 giờ"),
                    (360, "6 giờ"),
                ],
                default=60,
                verbose_name="Chu kỳ tự động reset ESP",
            ),
        ),
    ]
