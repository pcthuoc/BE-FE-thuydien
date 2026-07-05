from django.core.management.base import BaseCommand

from station.models.watershed import WatershedZone
from station.services import fetch_and_store


class Command(BaseCommand):
    help = 'Fetch Meteoblue weather forecast for all watershed zones (runs daily via cron)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--zone', type=int, default=None,
            help='Chỉ fetch cho zone ID này (không truyền = tất cả)'
        )
        parser.add_argument(
            '--force', action='store_true',
            help='Bắt buộc gọi API dù đã có cache hôm nay'
        )

    def handle(self, *args, **options):
        zone_id = options['zone']
        force = options['force']

        if zone_id:
            zones = WatershedZone.objects.filter(pk=zone_id)
        else:
            zones = WatershedZone.objects.all()

        if not zones.exists():
            self.stdout.write(self.style.WARNING('Không có lưu vực nào.'))
            return

        ok = fail = 0
        for zone in zones:
            result = fetch_and_store(zone, force=force)
            if result:
                ok += 1
                self.stdout.write(self.style.SUCCESS(f'  [OK]   {zone.name}'))
            else:
                fail += 1
                self.stdout.write(self.style.ERROR(f'  [FAIL] {zone.name}'))

        self.stdout.write(f'\nHoàn thành: {ok} OK, {fail} lỗi.')
