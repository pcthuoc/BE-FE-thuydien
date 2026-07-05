"""
Management command: kiểm tra ACL thực tế trên broker và fix nếu thiếu.

Usage:
    python manage.py mqtt_check_acl          # chỉ check + in ra
    python manage.py mqtt_check_acl --fix    # check + apply fix nếu thiếu
"""
import json

from django.core.management.base import BaseCommand

from mqtt_service.device_manager import _send_command, ensure_all_acl


class Command(BaseCommand):
    help = "Kiểm tra ACL device-role trên broker, tùy chọn --fix để apply lại"

    def add_arguments(self, parser):
        parser.add_argument(
            "--fix",
            action="store_true",
            help="Apply lại ensure_all_acl() nếu thiếu ACL",
        )

    def handle(self, *args, **options):
        self.stdout.write("=== Kiểm tra ACL 'device-role' trên broker ===\n")

        resp = _send_command([{"command": "getRole", "rolename": "device-role"}])
        if not resp:
            self.stderr.write(self.style.ERROR(
                "Không nhận được response từ broker. "
                "Kiểm tra MQTT_BROKER, MQTT_USER, MQTT_PASS trong env."
            ))
            return

        role_data = resp.get("responses", [{}])[0].get("data", {})
        acls = role_data.get("role", {}).get("acls", [])

        if not acls:
            self.stderr.write(self.style.WARNING("Không tìm thấy ACL nào trong device-role."))
        else:
            self.stdout.write(f"Tìm thấy {len(acls)} ACL entry:\n")
            for acl in acls:
                self.stdout.write(f"  [{acl.get('acltype')}] {acl.get('topic')}  allow={acl.get('allow')}")

        # Kiểm tra có ack chưa
        has_ack = any(
            acl.get("acltype") == "publishClientSend" and "ack" in acl.get("topic", "")
            for acl in acls
        )

        if has_ack:
            self.stdout.write(self.style.SUCCESS("\n✓ ACL publishClientSend station/%u/ack đã có."))
        else:
            self.stdout.write(self.style.WARNING("\n✗ THIẾU ACL publishClientSend station/%u/ack!"))
            if options["fix"]:
                self.stdout.write("Đang apply ensure_all_acl()...")
                ensure_all_acl()
                self.stdout.write(self.style.SUCCESS("Done. Thử lại ack từ firmware."))
            else:
                self.stdout.write("Chạy lại với --fix để tự động sửa.")
