# Tăng độ chính xác forecast_lat / forecast_lon: decimal_places 6 → 14

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('station', '0042_remove_xtx_xa_duplicates'),
    ]

    operations = [
        migrations.AlterField(
            model_name='watershedzone',
            name='forecast_lat',
            field=models.DecimalField(
                blank=True, decimal_places=14, max_digits=18,
                null=True, verbose_name='Latitude dự báo',
            ),
        ),
        migrations.AlterField(
            model_name='watershedzone',
            name='forecast_lon',
            field=models.DecimalField(
                blank=True, decimal_places=14, max_digits=18,
                null=True, verbose_name='Longitude dự báo',
            ),
        ),
    ]
