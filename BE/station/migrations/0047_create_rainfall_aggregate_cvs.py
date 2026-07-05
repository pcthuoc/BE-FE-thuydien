"""
Tạo 2 CalculatedValue cho bài toán mưa lưu vực:
  - Mua_tong : tích lũy gộp tất cả trạm (sum Mua_1, Mua_2, ...) — dùng cho chart line
  - Mua_cv   : mưa lưu vực trung bình N trạm mỗi 15 phút (rainfall_avg) — dùng cho chart bar + card
"""
from django.db import migrations


def create_rainfall_aggregates(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")

    # Mua_tong: tổng tích lũy gộp — source là Mua_1, Mua_2 (sum, bỏ qua trạm offline)
    CalculatedValue.objects.update_or_create(
        code="Mua_tong",
        defaults=dict(
            name="Tổng tích lũy mưa lưu vực",
            unit="mm",
            calc_group="rainfall",
            calc_method="sum",
            formula="Mua_1,Mua_2",
            display_group="MƯA LƯU VỰC 24H",
            display_order=10,
            color="info",
            is_active=True,
        ),
    )

    # Mua_cv: trung bình lượng mưa 15 phút của N trạm (rainfall_avg)
    # formula = danh sách code CV tích lũy từng trạm, tách bằng dấu phẩy
    CalculatedValue.objects.update_or_create(
        code="Mua_cv",
        defaults=dict(
            name="Mưa lưu vực",
            unit="mm",
            calc_group="rainfall",
            calc_method="rainfall_avg",
            formula="Mua_1,Mua_2",
            source_calculated=None,
            display_group="MƯA LƯU VỰC 24H",
            display_order=11,
            color="primary",
            is_active=True,
        ),
    )


def remove_rainfall_aggregates(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    CalculatedValue.objects.filter(code__in=["Mua_tong", "Mua_cv"]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("station", "0046_alter_calculatedvalue_calc_method"),
    ]

    operations = [
        migrations.RunPython(create_rainfall_aggregates, remove_rainfall_aggregates),
    ]
