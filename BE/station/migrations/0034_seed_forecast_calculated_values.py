from django.db import migrations


NEW_VALUES = [
    {
        "code": "Q_haluu_dubao",
        "name": "Q hạ lưu dự báo",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG VÀO",
        "display_order": 4,
        "calc_method": "formula",
        "formula": "",
        "color": "primary",
    },
    {
        "code": "Z_ho_dubao",
        "name": "Mực nước hồ chứa dự báo",
        "unit": "m",
        "display_group": "MỰC NƯỚC - DUNG TÍCH",
        "display_order": 4,
        "calc_method": "formula",
        "formula": "",
        "color": "success",
    },
    {
        "code": "Z_haluu_dubao",
        "name": "Mực nước hạ lưu dự báo",
        "unit": "m",
        "display_group": "MỰC NƯỚC - DUNG TÍCH",
        "display_order": 5,
        "calc_method": "formula",
        "formula": "",
        "color": "success",
    },
    {
        "code": "V_haluu",
        "name": "Dung tích hạ lưu",
        "unit": "m³",
        "display_group": "MỰC NƯỚC - DUNG TÍCH",
        "display_order": 6,
        "calc_method": "formula",
        "formula": "",
        "color": "success",
    },
]


def apply(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    for item in NEW_VALUES:
        CalculatedValue.objects.update_or_create(code=item["code"], defaults=item)


def revert(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    codes = [item["code"] for item in NEW_VALUES]
    CalculatedValue.objects.filter(code__in=codes).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('station', '0033_add_factor_symbol_fields'),
    ]

    operations = [
        migrations.RunPython(apply, revert),
    ]
