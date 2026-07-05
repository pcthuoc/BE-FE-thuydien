"""
Fix thiết kế CV mưa:
  - Mua_tong: giữ nguyên (sum Mua_1,Mua_2 — tích lũy gộp cho chart line)
  - Mua_cv:   đổi từ rainfall_delta(Mua_tong) → rainfall_avg(Mua_1,Mua_2)
              = trung bình lượng mưa 15 phút N trạm, bỏ qua trạm offline

Thiết kế mới:
  formula của Mua_cv = "Mua_1,Mua_2" (list CV tích lũy từng trạm)
  Engine _compute_rainfall_avg tự tính delta từng trạm rồi lấy trung bình.

Khi thêm trạm mưa mới Mua_n:
  - Mua_tong.formula thêm Mua_n
  - Mua_cv.formula   thêm Mua_n  ← AddRainStationView đã được cập nhật
"""
from django.db import migrations


def fix_mua_cv(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")

    # Xác định danh sách trạm mưa hiện có (code dạng Mua_\d+)
    import re
    mua_codes = sorted(
        CalculatedValue.objects.filter(calc_method="direct", calc_group="rainfall")
        .values_list("code", flat=True),
        key=lambda c: int(re.search(r'\d+', c).group()) if re.search(r'\d+', c) else 0,
    )
    formula = ",".join(mua_codes) or "Mua_1,Mua_2"

    # Cập nhật Mua_cv: đổi sang rainfall_avg, xoá source_calculated
    CalculatedValue.objects.filter(code="Mua_cv").update(
        calc_method="rainfall_avg",
        formula=formula,
        source_calculated_id=None,
        name="Mưa lưu vực",
        display_group="MƯA LƯU VỰC 24H",
    )

    # Đồng bộ display_group của Mua_tong
    CalculatedValue.objects.filter(code="Mua_tong").update(
        display_group="MƯA LƯU VỰC 24H",
        name="Tổng tích lũy mưa lưu vực",
    )


def revert_mua_cv(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    mua_tong = CalculatedValue.objects.filter(code="Mua_tong").first()
    CalculatedValue.objects.filter(code="Mua_cv").update(
        calc_method="rainfall_delta",
        formula="",
        source_calculated=mua_tong,
    )


class Migration(migrations.Migration):

    dependencies = [
        ("station", "0051_add_operation_models"),
    ]

    operations = [
        migrations.RunPython(fix_mua_cv, revert_mua_cv),
    ]
