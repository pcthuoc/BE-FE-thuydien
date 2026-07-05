import logging

from django.core.management.base import BaseCommand
from django.conf import settings

from mqtt_service.device_manager import ensure_all_acl
from mqtt_service.listener import start_listener


class Command(BaseCommand):
    help = "Chạy MQTT listener — subscribe station/# và in mọi message"

    def add_arguments(self, parser):
        parser.add_argument(
            "--skip-acl",
            action="store_true",
            help="Bỏ qua bước thiết lập ACL trước khi chạy listener",
        )

    def handle(self, *args, **options):
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        )
        skip_acl = bool(options.get("skip_acl")) or bool(
            getattr(settings, "MQTT_SKIP_ACL_SETUP", False)
        )

        if skip_acl:
            self.stdout.write(self.style.WARNING("Bỏ qua thiết lập ACL (local mode)."))
        else:
            self.stdout.write("Thiết lập ACL cho admin + devices...")
            ensure_all_acl()

        self.stdout.write(self.style.SUCCESS("Khởi động MQTT listener..."))
        start_listener()
