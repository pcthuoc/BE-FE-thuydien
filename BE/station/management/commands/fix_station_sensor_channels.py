"""
Management command: fix_station_sensor_channels

2 giai đoạn:
  Phase 1 — Fix channel_code sai:
    StationSensor cho tcp/rs485_1/rs485_2/iec62056 đôi khi được tạo với
    channel_code = register_address (số nguyên) thay vì firmware V-code (V1, V2…).
    Command tìm sensor model tương ứng rồi sửa lại đúng channel_code.

  Phase 2 — Backfill snapshot:
    Với mọi StationSensor (kể cả di/encoder/analog),
    nạp last_raw_value / last_real_value / last_measured_at từ SensorReading mới nhất.

Usage:
    python manage.py fix_station_sensor_channels
    python manage.py fix_station_sensor_channels --station-id 11
    python manage.py fix_station_sensor_channels --phase 1   # chỉ fix channel_code
    python manage.py fix_station_sensor_channels --phase 2   # chỉ backfill snapshot
    python manage.py fix_station_sensor_channels --dry-run   # kiểm tra không ghi
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


# Map channel_type → sensor model class (lazy import để tránh app-not-ready)
def _get_model_for_type(channel_type):
    from station.models import (
        ModbusTcpSensorConfig,
        RS485Bus1SensorConfig,
        RS485Bus2SensorConfig,
        IEC62056SensorConfig,
    )
    return {
        "tcp":      ModbusTcpSensorConfig,
        "rs485_1":  RS485Bus1SensorConfig,
        "rs485_2":  RS485Bus2SensorConfig,
        "iec62056": IEC62056SensorConfig,
    }.get(channel_type)


def _is_register_address(channel_code: str) -> bool:
    """Trả True nếu channel_code trông như register address (số nguyên thuần)."""
    try:
        int(channel_code)
        return True
    except (ValueError, TypeError):
        return False


class Command(BaseCommand):
    help = "Sửa channel_code sai và backfill snapshot cho tất cả StationSensor."

    def add_arguments(self, parser):
        parser.add_argument(
            "--station-id", type=int, default=None,
            help="Chỉ xử lý trạm có id này (mặc định: tất cả trạm).",
        )
        parser.add_argument(
            "--phase", type=int, choices=[1, 2], default=None,
            help="1=chỉ fix channel_code, 2=chỉ backfill snapshot (mặc định: cả 2).",
        )
        parser.add_argument(
            "--dry-run", action="store_true",
            help="Chỉ in ra thay đổi, không ghi DB.",
        )

    def handle(self, *args, **options):
        from station.models.calculated import StationSensor
        from station.models.reading import SensorReading

        station_id = options["station_id"]
        phase      = options["phase"]
        dry_run    = options["dry_run"]

        qs = StationSensor.objects.select_related("station").all()
        if station_id:
            qs = qs.filter(station_id=station_id)

        sensors = list(qs.order_by("station_id", "channel_type", "channel_code"))
        self.stdout.write(f"Tổng StationSensor cần xử lý: {len(sensors)}")
        if dry_run:
            self.stdout.write(self.style.WARNING("=== DRY RUN — không ghi DB ==="))

        run_phase1 = phase in (None, 1)
        run_phase2 = phase in (None, 2)

        # ── Phase 1: Fix channel_code sai ──────────────────────
        if run_phase1:
            self.stdout.write("\n--- Phase 1: Fix channel_code sai ---")
            fixed = 0
            skipped = 0

            for ss in sensors:
                if not _is_register_address(ss.channel_code):
                    # channel_code đã là V-code hoặc DI1/E1/A1... → bỏ qua
                    continue

                model = _get_model_for_type(ss.channel_type)
                if model is None:
                    # analog/encoder/di không dùng register address → cảnh báo
                    self.stdout.write(self.style.WARNING(
                        f"  WARN  id={ss.id} {ss.channel_type}/{ss.channel_code}"
                        f" — kiểu không dùng register, bỏ qua"
                    ))
                    skipped += 1
                    continue

                try:
                    register_addr = int(ss.channel_code)
                    sensor_cfg = model.objects.get(
                        station=ss.station,
                        register_address=register_addr,
                    )
                except model.DoesNotExist:
                    self.stdout.write(self.style.ERROR(
                        f"  ERROR id={ss.id} {ss.channel_type}/{ss.channel_code}"
                        f" station={ss.station_id}"
                        f" — không tìm thấy sensor với register_address={register_addr}"
                    ))
                    skipped += 1
                    continue
                except model.MultipleObjectsReturned:
                    self.stdout.write(self.style.ERROR(
                        f"  ERROR id={ss.id} {ss.channel_type}/{ss.channel_code}"
                        f" station={ss.station_id}"
                        f" — nhiều sensor cùng register_address={register_addr}, bỏ qua"
                    ))
                    skipped += 1
                    continue

                new_code = sensor_cfg.channel_code
                self.stdout.write(
                    f"  FIX   id={ss.id} {ss.channel_type}/{ss.channel_code}"
                    f" → {new_code}  ({sensor_cfg.sensor_name})"
                )
                if not dry_run:
                    # Kiểm tra unique_together — nếu conflict thì MERGE:
                    # chuyển tất cả FK từ bản ghi cũ (ss) → bản ghi đúng (conflict) rồi xóa ss
                    conflict = StationSensor.objects.filter(
                        station=ss.station,
                        channel_type=ss.channel_type,
                        channel_code=new_code,
                    ).exclude(pk=ss.pk).first()
                    if conflict:
                        self.stdout.write(self.style.WARNING(
                            f"         MERGE id={ss.id} → id={conflict.id} (chuyển FK + xóa bản cũ)"
                        ))
                        self._merge_station_sensor(ss, conflict)
                        fixed += 1
                        continue
                    ss.channel_code = new_code
                    ss.save(update_fields=["channel_code"])
                    fixed += 1
                else:
                    fixed += 1

            self.stdout.write(
                self.style.SUCCESS(f"Phase 1 xong: fixed={fixed}, skipped={skipped}")
            )

            # Reload list sau khi fix (để phase 2 dùng channel_code mới)
            if not dry_run:
                sensors = list(qs.order_by("station_id", "channel_type", "channel_code"))

        # ── Phase 2: Backfill snapshot ─────────────────────────
        if run_phase2:
            self.stdout.write("\n--- Phase 2: Backfill snapshot ---")
            updated = 0
            no_data = 0

            for ss in sensors:
                latest = (
                    SensorReading.objects
                    .filter(
                        station=ss.station,
                        channel_type=ss.channel_type,
                        channel_code=ss.channel_code,
                        real_value__isnull=False,
                    )
                    .order_by("-measured_at")
                    .values("raw_value", "real_value", "measured_at")
                    .first()
                )

                if latest is None:
                    self.stdout.write(
                        f"  NODATA id={ss.id} {ss.channel_type}/{ss.channel_code}"
                        f" station={ss.station_id}"
                    )
                    no_data += 1
                    continue

                self.stdout.write(
                    f"  SET   id={ss.id} {ss.channel_type}/{ss.channel_code}"
                    f" → real={latest['real_value']} at={latest['measured_at']}"
                )
                if not dry_run:
                    StationSensor.objects.filter(pk=ss.pk).update(
                        last_raw_value=latest["raw_value"],
                        last_real_value=latest["real_value"],
                        last_measured_at=latest["measured_at"],
                    )
                    updated += 1
                else:
                    updated += 1

            self.stdout.write(
                self.style.SUCCESS(f"Phase 2 xong: updated={updated}, no_data={no_data}")
            )

        self.stdout.write(self.style.SUCCESS("\nHoàn tất!"))

    def _merge_station_sensor(self, old_ss, new_ss):
        """
        Chuyển tất cả FK CalculatedValue trỏ vào old_ss → new_ss, rồi xóa old_ss.
        Nếu new_ss chưa có snapshot mà old_ss có → copy sang.
        """
        from station.models.calculated import CalculatedValue

        CalculatedValue.objects.filter(source_sensor=old_ss).update(source_sensor=new_ss)
        CalculatedValue.objects.filter(secondary_sensor=old_ss).update(secondary_sensor=new_ss)

        # Copy snapshot nếu new chưa có
        if new_ss.last_real_value is None and old_ss.last_real_value is not None:
            new_ss.last_raw_value = old_ss.last_raw_value
            new_ss.last_real_value = old_ss.last_real_value
            new_ss.last_measured_at = old_ss.last_measured_at
            new_ss.save(update_fields=["last_raw_value", "last_real_value", "last_measured_at"])

        old_ss.delete()

