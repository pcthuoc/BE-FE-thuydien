from django.db import migrations


UPDATES = [
    # Sửa calc_method
    {"code": "Q_vao_ho", "calc_method": "balance"},
    {"code": "Q_vao_tbt", "calc_method": "moving_avg"},
]

NEW_VALUES = [
    {
        "code": "Q_phat",
        "name": "Q phát",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG QUA NHÀ MÁY",
        "display_order": 3,
        "calc_method": "formula",
        "formula": "v1 + v2",
        "color": "info",
    },
    {
        "code": "Q_xa",
        "name": "Q xả tổng",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG XẢ",
        "display_order": 4,
        "calc_method": "formula",
        "formula": "v1 + v2",
        "color": "danger",
    },
    {
        "code": "Q_haluu",
        "name": "Q hạ du",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG XẢ",
        "display_order": 5,
        "calc_method": "formula",
        "formula": "v1 + v2",
        "color": "danger",
    },
]


def apply(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    for item in UPDATES:
        CalculatedValue.objects.filter(code=item["code"]).update(calc_method=item["calc_method"])
    for item in NEW_VALUES:
        CalculatedValue.objects.update_or_create(code=item["code"], defaults=item)


def revert(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    CalculatedValue.objects.filter(code="Q_vao_ho").update(calc_method="interpolation")
    CalculatedValue.objects.filter(code="Q_vao_tbt").update(calc_method="formula")
    CalculatedValue.objects.filter(code__in=["Q_phat", "Q_xa", "Q_haluu"]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("station", "0028_calculatedvalue_add_calc_fields"),
    ]

    operations = [
        migrations.RunPython(apply, revert),
    ]
