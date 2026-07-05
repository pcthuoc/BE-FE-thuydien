from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('station', '0037_add_rainfall_reset_log'),
    ]

    operations = [
        migrations.AddField(
            model_name='stationsensor',
            name='last_raw_value',
            field=models.DecimalField(
                blank=True, decimal_places=6, max_digits=20,
                null=True, verbose_name='Raw mới nhất',
            ),
        ),
        migrations.AddField(
            model_name='stationsensor',
            name='last_real_value',
            field=models.DecimalField(
                blank=True, decimal_places=6, max_digits=20,
                null=True, verbose_name='Real mới nhất',
            ),
        ),
        migrations.AddField(
            model_name='stationsensor',
            name='last_measured_at',
            field=models.DateTimeField(
                blank=True, null=True, verbose_name='Thời điểm đo mới nhất',
            ),
        ),
    ]
