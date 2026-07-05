from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ("station", "0038_add_last_snapshot_to_stationsensor"),
    ]

    operations = [
        migrations.CreateModel(
            name="StationAutoReset",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "interval_minutes",
                    models.IntegerField(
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
                        verbose_name="Chu kỳ reset",
                    ),
                ),
                (
                    "is_enabled",
                    models.BooleanField(default=True, verbose_name="Kích hoạt"),
                ),
                (
                    "last_sent_at",
                    models.DateTimeField(
                        blank=True,
                        null=True,
                        verbose_name="Lần reset gần nhất",
                    ),
                ),
                (
                    "created_at",
                    models.DateTimeField(default=django.utils.timezone.now),
                ),
                (
                    "station",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="auto_reset_config",
                        to="station.station",
                        verbose_name="Trạm",
                    ),
                ),
            ],
            options={
                "verbose_name": "Cấu hình tự động reset trạm",
                "verbose_name_plural": "Cấu hình tự động reset trạm",
                "ordering": ["station"],
            },
        ),
    ]
