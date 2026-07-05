from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('station', '0048_add_plant_config_to_siteprofile'),
    ]

    operations = [
        migrations.CreateModel(
            name='PrecipForecast',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('forecast_date', models.DateField(verbose_name='Ngày dự báo')),
                ('fetched_at', models.DateTimeField(auto_now=True)),
                ('data', models.JSONField(default=dict)),
                ('zone', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='precip_forecasts',
                    to='station.watershedzone',
                )),
            ],
            options={
                'ordering': ['forecast_date'],
                'unique_together': {('zone', 'forecast_date')},
            },
        ),
    ]
