"""
Management command: send_transmission
======================================
Gửi dữ liệu thủ công — dispatch theo receiver_type.

    SO_TNMT, CUC_TNN, ...   →  station/services/sotnmt_transmitter.py  (WebService_01)
    BO_CONG_THUONG           →  station/services/bct_transmitter.py
    SO_NNMT_FTP03            →  station/services/ftp02_transmitter.py

Cách dùng:
    # Gửi tất cả DataTransmission đang active
    python3 manage.py send_transmission

    # Gửi theo ID cụ thể
    python3 manage.py send_transmission --id 3

    # Chỉ in file sẽ gửi, KHÔNG upload thật (chỉ dùng được với FTP03)
    python3 manage.py send_transmission --dry-run

    # Lọc theo receiver_type
    python3 manage.py send_transmission --receiver SO_NNMT_FTP03
"""

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Gửi dữ liệu thủ công (dispatch theo receiver_type)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--id',
            type=int,
            dest='trans_id',
            help='PK của DataTransmission cụ thể',
        )
        parser.add_argument(
            '--receiver',
            dest='receiver',
            help='Chỉ chạy transmissions theo receiver_type này (VD: SO_NNMT_FTP03)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='[FTP03 only] In nội dung file sẽ gửi, không upload thật',
        )

    def handle(self, *args, **options):
        from datetime import datetime, timezone as dt_tz

        from station.models.calculated import CalculatedReading
        from station.models.data_transmission import (
            DataTransmission,
            RECEIVER_BO_CONG_THUONG,
            RECEIVER_SO_NNMT_FTP03,
        )
        from station.services.ftp02_transmitter import (
            build_file_content,
            build_filename,
            transmit_ftp02,
        )
        from station.services.sotnmt_transmitter import transmit_all as transmit_webservice
        from station.services.bct_transmitter import transmit_all as transmit_bct

        trans_id = options.get('trans_id')
        receiver = options.get('receiver')
        dry_run  = options.get('dry_run', False)

        # ── Chọn queryset ─────────────────────────────────────────
        qs = DataTransmission.objects.filter(is_active=True)
        if trans_id:
            qs = DataTransmission.objects.filter(pk=trans_id)
            if not qs.exists():
                raise CommandError(f'Không tìm thấy DataTransmission pk={trans_id}')
        if receiver:
            qs = qs.filter(receiver_type=receiver)

        if not qs.exists():
            raise CommandError('Không có DataTransmission nào khớp điều kiện.')

        now = datetime.now(tz=dt_tz.utc)

        for trans in qs.order_by('pk'):
            self.stdout.write(
                self.style.HTTP_INFO(
                    f'\n══ [{trans.get_receiver_type_display()}] '
                    f'{trans.name} | {trans.province_code}/{trans.plant_symbol} ══'
                )
            )

            # ── Bộ Công Thương ────────────────────────────────────
            if trans.receiver_type == RECEIVER_BO_CONG_THUONG:
                stats = transmit_bct(trans, now=now)
                self.stdout.write(
                    f'  ok={stats["ok"]} fail={stats["fail"]} skip={stats["skip"]}'
                )

            # ── FTP_02 (Sở NN&MT FTP03) ───────────────────────────
            elif trans.receiver_type == RECEIVER_SO_NNMT_FTP03:
                factors = (
                    trans.factors
                    .filter(status__in=['live', 'test'])
                    .select_related('calculated_value')
                )
                if not factors.exists():
                    self.stdout.write('  (không có factor nào)')
                    continue

                if dry_run:
                    for factor in factors:
                        cv = factor.calculated_value
                        if cv is None:
                            self.stdout.write(
                                f'  SKIP {factor.symbol}: chưa có CalculatedValue'
                            )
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
                            f'\n  [DRY-RUN]\n'
                            f'  File:    {filename}\n'
                            f'  Content: {content.strip()}'
                        )
                else:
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
                        f'  ok={stats["ok"]} fail={stats["fail"]} skip={stats["skip"]}'
                    )

            # ── WebService_01 (SO_TNMT, CUC_TNN, ...) ────────────
            else:
                stats = transmit_webservice(trans, now=now)
                for d in stats.get('details', []):
                    if d['success']:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'  ✓ {d["symbol"]}  value={d["value"]}'
                            )
                        )
                    else:
                        self.stdout.write(
                            self.style.ERROR(
                                f'  ✗ {d["symbol"]}  [{d["error"]}]'
                            )
                        )
                self.stdout.write(
                    f'  ok={stats["ok"]} fail={stats["fail"]} skip={stats["skip"]}'
                )

        self.stdout.write(self.style.SUCCESS('\nXong.'))
