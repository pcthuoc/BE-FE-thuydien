"""
Migration: Gộp byte_order + word_order → register_order (BE/LE/MBE/MLE)

Mapping dữ liệu cũ:
  big   + big   → BE   (ABCD — Big-Endian)
  big   + little → MBE  (CDAB — Mid Big-Endian)
  little + big   → MLE  (BADC — Mid Little-Endian)
  little + little → LE  (DCBA — Little-Endian)
"""

from django.db import migrations, models


def forward_migrate(apps, schema_editor):
    MAPPING = {
        ("big",    "big"):    "BE",
        ("big",    "little"): "MBE",
        ("little", "big"):    "MLE",
        ("little", "little"): "LE",
    }
    for ModelName in ("RS485Bus1SensorConfig", "RS485Bus2SensorConfig", "ModbusTcpSensorConfig"):
        Model = apps.get_model("station", ModelName)
        for obj in Model.objects.all():
            key = (
                getattr(obj, "byte_order", "big") or "big",
                getattr(obj, "word_order", "big") or "big",
            )
            obj.register_order = MAPPING.get(key, "BE")
            obj.save(update_fields=["register_order"])


def reverse_migrate(apps, schema_editor):
    REVERSE = {
        "BE":  ("big",    "big"),
        "MBE": ("big",    "little"),
        "MLE": ("little", "big"),
        "LE":  ("little", "little"),
    }
    for ModelName in ("RS485Bus1SensorConfig", "RS485Bus2SensorConfig", "ModbusTcpSensorConfig"):
        Model = apps.get_model("station", ModelName)
        for obj in Model.objects.all():
            byte_order, word_order = REVERSE.get(obj.register_order, ("big", "big"))
            obj.byte_order = byte_order
            obj.word_order = word_order
            obj.save(update_fields=["byte_order", "word_order"])


class Migration(migrations.Migration):

    dependencies = [
        ("station", "0023_change_unique_to_channel_code"),
    ]

    operations = [
        # 1. Thêm register_order (cho phép null tạm thời để migration dữ liệu)
        migrations.AddField(
            model_name="rs485bus1sensorconfig",
            name="register_order",
            field=models.CharField(
                blank=True,
                max_length=3,
                verbose_name="Register Order",
            ),
        ),
        migrations.AddField(
            model_name="rs485bus2sensorconfig",
            name="register_order",
            field=models.CharField(
                blank=True,
                max_length=3,
                verbose_name="Register Order",
            ),
        ),
        migrations.AddField(
            model_name="modbustcpsensorconfig",
            name="register_order",
            field=models.CharField(
                blank=True,
                max_length=3,
                verbose_name="Register Order",
            ),
        ),
        # 2. Chuyển đổi dữ liệu cũ → register_order
        migrations.RunPython(forward_migrate, reverse_migrate),
        # 3. Xóa byte_order và word_order
        migrations.RemoveField(model_name="rs485bus1sensorconfig", name="byte_order"),
        migrations.RemoveField(model_name="rs485bus1sensorconfig", name="word_order"),
        migrations.RemoveField(model_name="rs485bus2sensorconfig", name="byte_order"),
        migrations.RemoveField(model_name="rs485bus2sensorconfig", name="word_order"),
        migrations.RemoveField(model_name="modbustcpsensorconfig", name="byte_order"),
        migrations.RemoveField(model_name="modbustcpsensorconfig", name="word_order"),
        # 4. Cập nhật choices + default cho register_order
        migrations.AlterField(
            model_name="rs485bus1sensorconfig",
            name="register_order",
            field=models.CharField(
                choices=[
                    ("BE",  "BE — ABCD (Big-Endian)"),
                    ("LE",  "LE — DCBA (Little-Endian)"),
                    ("MBE", "MBE — CDAB (Mid Big-Endian)"),
                    ("MLE", "MLE — BADC (Mid Little-Endian)"),
                ],
                default="BE",
                max_length=3,
                verbose_name="Register Order",
            ),
        ),
        migrations.AlterField(
            model_name="rs485bus2sensorconfig",
            name="register_order",
            field=models.CharField(
                choices=[
                    ("BE",  "BE — ABCD (Big-Endian)"),
                    ("LE",  "LE — DCBA (Little-Endian)"),
                    ("MBE", "MBE — CDAB (Mid Big-Endian)"),
                    ("MLE", "MLE — BADC (Mid Little-Endian)"),
                ],
                default="BE",
                max_length=3,
                verbose_name="Register Order",
            ),
        ),
        migrations.AlterField(
            model_name="modbustcpsensorconfig",
            name="register_order",
            field=models.CharField(
                choices=[
                    ("BE",  "BE — ABCD (Big-Endian)"),
                    ("LE",  "LE — DCBA (Little-Endian)"),
                    ("MBE", "MBE — CDAB (Mid Big-Endian)"),
                    ("MLE", "MLE — BADC (Mid Little-Endian)"),
                ],
                default="BE",
                max_length=3,
                verbose_name="Register Order",
            ),
        ),
    ]
