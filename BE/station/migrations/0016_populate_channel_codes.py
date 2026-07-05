from django.db import migrations


def populate_channel_codes(apps, schema_editor):
    """Assign V1, V2... to existing dynamic sensors that have no channel_code."""
    for model_name in (
        "RS485Bus1SensorConfig",
        "RS485Bus2SensorConfig",
        "ModbusTcpSensorConfig",
        "IEC62056SensorConfig",
    ):
        Model = apps.get_model("station", model_name)
        # Group by station
        station_ids = Model.objects.values_list("station_id", flat=True).distinct()
        for sid in station_ids:
            sensors = Model.objects.filter(station_id=sid, channel_code="").order_by("pk")
            for i, sensor in enumerate(sensors, start=1):
                sensor.channel_code = f"V{i}"
                sensor.save(update_fields=["channel_code"])


class Migration(migrations.Migration):

    dependencies = [
        ('station', '0015_add_channel_code_to_dynamic_sensors'),
    ]

    operations = [
        migrations.RunPython(populate_channel_codes, migrations.RunPython.noop),
    ]
