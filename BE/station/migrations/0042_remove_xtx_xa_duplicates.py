"""
Data migration: Remove duplicate A_XTT_xa (#12) and Q_XTT_xa (#13) from
group 'LƯU LƯỢNG XẢ' — these are identical to A_XTT_tt / Q_XTT_tt in group
'XẢ TỐI THIỂU'.

Before deletion, re-point Q_xa (code='Q_xa') secondary_calculated to
Q_XTT_tt (code='Q_XTT_tt') so the formula chain remains intact.
"""

from django.db import migrations


def remove_duplicate_calculated_values(apps, schema_editor):
    CalculatedValue = apps.get_model("station", "CalculatedValue")

    try:
        q_xtt_tt = CalculatedValue.objects.get(code="Q_XTT_tt")
    except CalculatedValue.DoesNotExist:
        # Already gone or never existed — nothing to do
        return

    # Re-point Q_xa.secondary_calculated → Q_XTT_tt (was Q_XTT_xa)
    CalculatedValue.objects.filter(code="Q_xa").update(secondary_calculated=q_xtt_tt)

    # Delete the duplicate entries from LƯU LƯỢNG XẢ
    CalculatedValue.objects.filter(
        code__in=["A_XTT_xa", "Q_XTT_xa"],
        display_group="LƯU LƯỢNG XẢ",
    ).delete()


def reverse_remove_duplicate_calculated_values(apps, schema_editor):
    """
    Reversal is not fully restorable (CalculatedReading rows are gone),
    but we recreate the CalculatedValue rows so the schema is consistent.
    """
    CalculatedValue = apps.get_model("station", "CalculatedValue")
    StationSensor = apps.get_model("station", "StationSensor")

    # Restore secondary_calc of Q_xa back to Q_XTT_xa (if it exists)
    try:
        q_xtt_xa = CalculatedValue.objects.get(code="Q_XTT_xa")
        CalculatedValue.objects.filter(code="Q_xa").update(secondary_calculated=q_xtt_xa)
        return
    except CalculatedValue.DoesNotExist:
        pass  # Need to recreate

    # Get reference sensors (best-effort — may not match original IDs)
    v1 = StationSensor.objects.filter(sensor_code="V1").first()
    v2 = StationSensor.objects.filter(sensor_code="V2").first()

    from station.models.interpolation import InterpolationTable  # noqa: local import
    # InterpolationTable not accessible via apps registry easily; use raw id
    table_id = 2  # HPQ_ver1_2 — same table used originally

    a_xtt_xa, _ = CalculatedValue.objects.get_or_create(
        code="A_XTT_xa",
        defaults=dict(
            name="Độ mở XTT",
            unit="m",
            display_group="LƯU LƯỢNG XẢ",
            display_order=2,
            calc_method="direct",
            source_sensor=v2,
            color="primary",
        ),
    )
    q_xtt_xa, _ = CalculatedValue.objects.get_or_create(
        code="Q_XTT_xa",
        defaults=dict(
            name="XTT",
            unit="m³/s",
            display_group="LƯU LƯỢNG XẢ",
            display_order=3,
            calc_method="interpolation",
            source_sensor=v1,
            secondary_sensor=v2,
            interpolation_table_id=table_id,
            color="primary",
        ),
    )
    CalculatedValue.objects.filter(code="Q_xa").update(secondary_calculated=q_xtt_xa)


class Migration(migrations.Migration):

    dependencies = [
        ("station", "0041_auto_reset_log"),
    ]

    operations = [
        migrations.RunPython(
            remove_duplicate_calculated_values,
            reverse_remove_duplicate_calculated_values,
        ),
    ]
