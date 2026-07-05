"""
Management command: import_station_data

Import stations and sensor configs from a JSON file (format ggg.json).

Usage:
    python manage.py import_station_data ggg.json
    python manage.py import_station_data ggg.json --dry-run
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.dateparse import parse_datetime


class Command(BaseCommand):
    help = "Import dữ liệu trạm và cấu hình sensor từ file JSON."

    def add_arguments(self, parser):
        parser.add_argument("json_file", help="Đường dẫn tới file JSON cần import")
        parser.add_argument(
            "--dry-run", action="store_true",
            help="Chỉ in ra thay đổi, không ghi DB",
        )

    def handle(self, *args, **options):
        from station.models import Station
        from station.models.sensor import (
            AnalogChannelConfig,
            EncoderChannelConfig,
            DigitalInputConfig,
            RS485Bus1SensorConfig,
            RS485Bus2SensorConfig,
            ModbusTcpSensorConfig,
            IEC62056SensorConfig,
        )

        json_path = Path(options["json_file"])
        if not json_path.exists():
            raise CommandError(f"Không tìm thấy file: {json_path}")

        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)

        dry_run = options["dry_run"]
        if dry_run:
            self.stdout.write(self.style.WARNING("=== DRY RUN — không ghi DB ===\n"))

        stations_data = data.get("stations", [])
        sensors_data = data.get("sensors", {})

        station_map = {}  # device_id -> Station instance

        with transaction.atomic():
            # ── 1. Import Stations ──────────────────────────────────
            self.stdout.write("--- Import Trạm ---")
            for s in stations_data:
                device_id = s["device_id"]
                defaults = {
                    "province_code": s.get("province_code", ""),
                    "plant_code": s.get("plant_code", ""),
                    "name": s.get("name", ""),
                    "longitude": s.get("longitude"),
                    "latitude": s.get("latitude"),
                    "station_status": s.get("station_status", "offline"),
                    "last_seen_at": parse_datetime(s["last_seen_at"]) if s.get("last_seen_at") else None,
                    "mqtt_password": s.get("mqtt_password", ""),
                    "is_active": s.get("is_active", True),
                    "debug_mode": s.get("debug_mode", False),
                    "device_wifi_ssid": s.get("device_wifi_ssid", ""),
                    "device_wifi_password": s.get("device_wifi_password", ""),
                    "device_mqtt_host": s.get("device_mqtt_host", ""),
                    "device_mqtt_port": s.get("device_mqtt_port"),
                    "device_firmware_version": s.get("device_firmware_version", ""),
                    "firmware_checksum": s.get("firmware_checksum", ""),
                    "firmware_uploaded_at": parse_datetime(s["firmware_uploaded_at"]) if s.get("firmware_uploaded_at") else None,
                    "ota_status": s.get("ota_status", ""),
                    "ota_progress": s.get("ota_progress", 0),
                    "ota_message": s.get("ota_message", ""),
                }
                if not dry_run:
                    station, created = Station.objects.update_or_create(
                        device_id=device_id,
                        defaults=defaults,
                    )
                    station_map[device_id] = station
                    action = "TẠO MỚI" if created else "CẬP NHẬT"
                else:
                    exists = Station.objects.filter(device_id=device_id).first()
                    action = "TẠO MỚI" if not exists else "CẬP NHẬT"
                    if exists:
                        station_map[device_id] = exists
                self.stdout.write(f"  [{action}] {device_id} — {s.get('name')}")

            # ── Helper ─────────────────────────────────────────────
            SENSOR_COMMON_FIELDS = [
                "unit", "calc_mode", "weight", "x1", "y1", "x2", "y2", "is_active",
            ]

            def common_defaults(item):
                return {f: item.get(f) for f in SENSOR_COMMON_FIELDS}

            def get_station(item):
                did = item["station_device_id"]
                st = station_map.get(did)
                if st is None and not dry_run:
                    raise CommandError(f"Không tìm thấy trạm: {did}")
                return st, did

            def upsert(model, lookup, defaults, label):
                if dry_run:
                    exists = model.objects.filter(**lookup).exists()
                    action = "CẬP NHẬT" if exists else "TẠO MỚI"
                    self.stdout.write(f"  [{action}] {label}")
                    return
                obj, created = model.objects.update_or_create(**lookup, defaults=defaults)
                action = "TẠO MỚI" if created else "CẬP NHẬT"
                self.stdout.write(f"  [{action}] {label}")

            # ── 2. Analog ──────────────────────────────────────────
            self.stdout.write("\n--- Analog ---")
            for item in sensors_data.get("analog", []):
                st, did = get_station(item)
                ch = item["channel_code"]
                defaults = {**common_defaults(item), "display_name": item.get("display_name", "")}
                if st:
                    upsert(AnalogChannelConfig, {"station": st, "channel_code": ch}, defaults, f"{did}/{ch}")
                else:
                    self.stdout.write(f"  [SKIP] {did}/{ch} — chưa có trạm")

            # ── 3. Encoder ─────────────────────────────────────────
            self.stdout.write("\n--- Encoder ---")
            for item in sensors_data.get("encoder", []):
                st, did = get_station(item)
                ch = item["channel_code"]
                defaults = {**common_defaults(item), "display_name": item.get("display_name", "")}
                if st:
                    upsert(EncoderChannelConfig, {"station": st, "channel_code": ch}, defaults, f"{did}/{ch}")
                else:
                    self.stdout.write(f"  [SKIP] {did}/{ch} — chưa có trạm")

            # ── 4. Digital Input ───────────────────────────────────
            self.stdout.write("\n--- Digital Input ---")
            for item in sensors_data.get("di", []):
                st, did = get_station(item)
                ch = item["channel_code"]
                defaults = {**common_defaults(item), "display_name": item.get("display_name", "")}
                if st:
                    upsert(DigitalInputConfig, {"station": st, "channel_code": ch}, defaults, f"{did}/{ch}")
                else:
                    self.stdout.write(f"  [SKIP] {did}/{ch} — chưa có trạm")

            # ── Helper: Modbus common fields ───────────────────────
            MODBUS_FIELDS = [
                "sensor_name", "slave_id", "register_address", "function_code",
                "data_type", "register_order", "scale", "poll_interval_sec",
            ]

            def modbus_defaults(item):
                d = {**common_defaults(item)}
                for f in MODBUS_FIELDS:
                    if f in item:
                        d[f] = item[f]
                return d

            # ── 5. RS485 Bus 1 ─────────────────────────────────────
            self.stdout.write("\n--- RS485 Bus 1 ---")
            for item in sensors_data.get("rs485_1", []):
                st, did = get_station(item)
                ch = item["channel_code"]
                defaults = modbus_defaults(item)
                if st:
                    upsert(RS485Bus1SensorConfig, {"station": st, "channel_code": ch}, defaults, f"{did}/{ch} ({item.get('sensor_name')})")
                else:
                    self.stdout.write(f"  [SKIP] {did}/{ch} — chưa có trạm")

            # ── 6. RS485 Bus 2 ─────────────────────────────────────
            self.stdout.write("\n--- RS485 Bus 2 ---")
            for item in sensors_data.get("rs485_2", []):
                st, did = get_station(item)
                ch = item["channel_code"]
                defaults = modbus_defaults(item)
                if st:
                    upsert(RS485Bus2SensorConfig, {"station": st, "channel_code": ch}, defaults, f"{did}/{ch} ({item.get('sensor_name')})")
                else:
                    self.stdout.write(f"  [SKIP] {did}/{ch} — chưa có trạm")

            # ── 7. Modbus TCP ──────────────────────────────────────
            self.stdout.write("\n--- Modbus TCP ---")
            for item in sensors_data.get("tcp", []):
                st, did = get_station(item)
                ch = item["channel_code"]
                defaults = {
                    **modbus_defaults(item),
                    "host": item.get("host", ""),
                    "port": item.get("port", 502),
                    "timeout_ms": item.get("timeout_ms", 3000),
                }
                if st:
                    upsert(ModbusTcpSensorConfig, {"station": st, "channel_code": ch}, defaults, f"{did}/{ch} ({item.get('sensor_name')})")
                else:
                    self.stdout.write(f"  [SKIP] {did}/{ch} — chưa có trạm")

            # ── 8. IEC 62056 ───────────────────────────────────────
            self.stdout.write("\n--- IEC 62056 ---")
            for item in sensors_data.get("iec62056", []):
                st, did = get_station(item)
                ch = item["channel_code"]
                defaults = {
                    **common_defaults(item),
                    "sensor_name": item.get("sensor_name", ""),
                    "baudrate": item.get("baudrate", 9600),
                    "parity": item.get("parity", "E"),
                    "stopbits": item.get("stopbits", 1),
                    "meter_address": item.get("meter_address", ""),
                    "protocol_mode": item.get("protocol_mode", "C"),
                    "obis_code": item.get("obis_code", ""),
                }
                if st:
                    upsert(IEC62056SensorConfig, {"station": st, "channel_code": ch}, defaults, f"{did}/{ch} ({item.get('sensor_name')})")
                else:
                    self.stdout.write(f"  [SKIP] {did}/{ch} — chưa có trạm")

            if dry_run:
                transaction.set_rollback(True)

        self.stdout.write(self.style.SUCCESS("\nHoàn thành import!"))
