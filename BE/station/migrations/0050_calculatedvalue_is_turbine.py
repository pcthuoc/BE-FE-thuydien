from django.db import migrations, models


def mark_turbines(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    CalculatedValue.objects.filter(code__in=["Q_H1", "Q_H2"]).update(is_turbine=True)


class Migration(migrations.Migration):

    dependencies = [
        ('station', '0049_add_precipforecast'),
    ]

    operations = [
        migrations.AddField(
            model_name='calculatedvalue',
            name='is_turbine',
            field=models.BooleanField(
                default=False,
                help_text='Đánh dấu đây là tổ máy phát điện — dùng để chọn trong lịch vận hành',
            ),
        ),
        migrations.RunPython(mark_turbines, migrations.RunPython.noop),
    ]
