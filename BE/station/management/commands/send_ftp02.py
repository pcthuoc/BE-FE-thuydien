"""
Management command: send_ftp02
==============================
Gửi dữ liệu thủ công theo chuẩn FTP_02 cho Sở TN&MT.

Cách dùng:
    # Gửi tất cả DataTransmission đang active
    python manage.py send_ftp02

    # Gửi theo ID cụ thể
    python manage.py send_ftp02 --id 3

    # Chỉ in file sẽ gửi, KHÔNG upload thật (dry-run)
    python manage.py send_ftp02 --dry-run

    # Gửi theo ID + dry-run
    python manage.py send_ftp02 --id 3 --dry-run
"""

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Gửi dữ liệu FTP_02 (chạy thủ công — không cần Celery)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--id',
            type=int,
            dest='trans_id',
            help='PK của DataTransmission cụ thể (bỏ qua để gửi tất cả)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Chỉ in nội dung file sẽ gửi, không upload thật',
        )

    def handle(self, *args, **options):
        from datetime import datetime, timezone as dt_tz

        from station.models.calculated import CalculatedReading
        from station.models.data_transmission import DataTransmission
        from station.services.ftp02_transmitter import (
            build_file_content,
            build_filename,
            transmit_ftp02,
        )

        trans_id = options.get('trans_id')
        dry_run  = options.get('dry_run', False)

        # ── Chọn danh sách transmission ──────────────────────────
        if trans_id:
            qs = DataTransmission.objects.filter(pk=trans_id)
            if not qs.exists():
                raise CommandError(f'Không tìm thấy DataTransmission pk={trans_id}')
        else:
            qs = DataTransmission.objects.filter(is_active=True)
            if not qs.exists():
                raise CommandError('Không có DataTransmission nào đang active.')

        now = datetime.now(tz=dt_tz.utc)

        for trans in qs:
            self.stdout.write(
                self.style.HTTP_INFO(
                    f'\n═══ {trans.name} | {trans.province_code}/{trans.plant_symbol} '
                    f'| {trans.endpoint_url} ═══'
                )
            )

            factors = (
                trans.factors
                .filter(status__in=['live', 'test'])
                .select_related('calculated_value')
            )

            if not factors.exists():
                self.stdout.write('  (không có factor nào)')
                continue

            # ── Dry-run: chỉ in nội dung ─────────────────────────
            if dry_run:
                for factor in factors:
                    cv = factor.calculated_value
                    if cv is None:
                        self.stdout.write(f'  SKIP {factor.symbol}: chưa có CalculatedValue')
                        continue
                    reading = (
                        CalculatedReading.objects
                        .filter(calculated_value=cv)
                        .order_by('-measured_at')
                        .first()
                    )
                    if reading is None:
                        self.stdout.write(
                            f'  SKIP {factor.symbol} ({cv.code}): không có reading'
                        )
                        continue

                    filename = build_filename(trans, factor, now)
                    content  = build_file_content(factor, reading)
                    self.stdout.write(
                        f'\n  [DRY-RUN] File: {filename}\n'
                        f'  Content: {content.strip()}'
                    )
                continue

            # ── Thật: upload FTP ─────────────────────────────────
            stats = transmit_ftp02(trans, now=now)

            for f in stats.get('files', []):
                if f['ok']:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'  ✓ {f["filename"]}  (value={f["value"]})'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.ERROR(
                            f'  ✗ {f["filename"]}  [{f["error"]}]'
                        )
                    )

            self.stdout.write(
                f'\n  Tổng: ok={stats["ok"]} fail={stats["fail"]} skip={stats["skip"]}'
            )

        self.stdout.write('\nXong.')
