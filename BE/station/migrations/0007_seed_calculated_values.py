from django.db import migrations


CALCULATED_VALUES = [
    # ── LƯU LƯỢNG VÀO ──────────────────────────────────
    {
        "code": "Q_vao_ho",
        "name": "Q vào - Hồ chứa",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG VÀO",
        "display_order": 1,
        "calc_method": "balance",
        "formula": "",
        "color": "primary",
    },
    {
        "code": "Q_vao_tbt",
        "name": "Q vào tbt - Hồ chứa",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG VÀO",
        "display_order": 2,
        "calc_method": "moving_avg",
        "formula": "",
        "color": "primary",
    },
    {
        "code": "Q_vao_dubao",
        "name": "Q vào dự báo - Hồ chứa",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG VÀO",
        "display_order": 3,
        "calc_method": "formula",
        "formula": "",
        "color": "primary",
    },

    # ── MỰC NƯỚC - DUNG TÍCH ────────────────────────────
    {
        "code": "Z_ho",
        "name": "Hồ chứa",
        "unit": "m",
        "display_group": "MỰC NƯỚC - DUNG TÍCH",
        "display_order": 1,
        "calc_method": "direct",
        "formula": "",
        "color": "success",
    },
    {
        "code": "V_ho",
        "name": "V - Hồ chứa",
        "unit": "m³",
        "display_group": "MỰC NƯỚC - DUNG TÍCH",
        "display_order": 2,
        "calc_method": "interpolation",
        "formula": "",
        "color": "success",
    },
    {
        "code": "Z_haluu",
        "name": "Hạ lưu",
        "unit": "m",
        "display_group": "MỰC NƯỚC - DUNG TÍCH",
        "display_order": 3,
        "calc_method": "direct",
        "formula": "",
        "color": "success",
    },

    # ── MƯA LƯU VỰC 24H ────────────────────────────────
    {
        "code": "Mua_1",
        "name": "Mưa trạm 1",
        "unit": "mm",
        "display_group": "MƯA LƯU VỰC 24H",
        "display_order": 1,
        "calc_method": "direct",
        "formula": "",
        "color": "warning",
    },
    {
        "code": "Mua_2",
        "name": "Mưa trạm 2",
        "unit": "mm",
        "display_group": "MƯA LƯU VỰC 24H",
        "display_order": 2,
        "calc_method": "direct",
        "formula": "",
        "color": "warning",
    },

    # ── LƯU LƯỢNG QUA NHÀ MÁY ──────────────────────────
    {
        "code": "Q_H1",
        "name": "Q - H1",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG QUA NHÀ MÁY",
        "display_order": 1,
        "calc_method": "interpolation",
        "formula": "",
        "color": "info",
    },
    {
        "code": "Q_H2",
        "name": "Q - H2",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG QUA NHÀ MÁY",
        "display_order": 2,
        "calc_method": "interpolation",
        "formula": "",
        "color": "info",
    },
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

    # ── LƯU LƯỢNG XẢ ────────────────────────────────────
    {
        "code": "Q_tran_td",
        "name": "Tràn tự do",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG XẢ",
        "display_order": 1,
        "calc_method": "interpolation",
        "formula": "",
        "color": "danger",
    },
    {
        "code": "A_XTT_xa",
        "name": "Độ mở XTT",
        "unit": "m",
        "display_group": "LƯU LƯỢNG XẢ",
        "display_order": 2,
        "calc_method": "direct",
        "formula": "",
        "color": "danger",
    },
    {
        "code": "Q_XTT_xa",
        "name": "XTT",
        "unit": "m³/s",
        "display_group": "LƯU LƯỢNG XẢ",
        "display_order": 3,
        "calc_method": "interpolation",
        "formula": "",
        "color": "danger",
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

    # ── XẢ TỐI THIỂU ───────────────────────────────────
    {
        "code": "A_XTT_tt",
        "name": "Độ mở XTT",
        "unit": "m",
        "display_group": "XẢ TỐI THIỂU",
        "display_order": 1,
        "calc_method": "direct",
        "formula": "",
        "color": "danger",
    },
    {
        "code": "Q_XTT_tt",
        "name": "XTT",
        "unit": "m³/s",
        "display_group": "XẢ TỐI THIỂU",
        "display_order": 2,
        "calc_method": "interpolation",
        "formula": "",
        "color": "danger",
    },
]


def seed_calculated_values(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    for item in CALCULATED_VALUES:
        CalculatedValue.objects.update_or_create(
            code=item["code"],
            defaults=item,
        )


def unseed_calculated_values(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    codes = [item["code"] for item in CALCULATED_VALUES]
    CalculatedValue.objects.filter(code__in=codes).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("station", "0006_stationsensor_calculatedvalue_calculatedreading"),
    ]

    operations = [
        migrations.RunPython(seed_calculated_values, unseed_calculated_values),
    ]
