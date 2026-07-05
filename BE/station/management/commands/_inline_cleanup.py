"""Cleanup stale StationSensor rows: channel_type='tcp' with numeric channel_code
('1'..'7') left over from pre-V* migration. Remap CalculatedValue FKs to the
correct V* StationSensor (matched by ModbusTcpSensorConfig.register_address)
then delete the stale rows."""
from django.db import transaction
from station.models import StationSensor, CalculatedValue
from station.models.sensor import ModbusTcpSensorConfig

with transaction.atomic():
    stale_qs = StationSensor.objects.filter(channel_type='tcp').exclude(channel_code__startswith='V')
    print(f"Stale rows: {stale_qs.count()}")
    deleted = 0
    remapped_cv = 0
    for stale in stale_qs:
        try:
            register_addr = int(stale.channel_code)
        except ValueError:
            print(f"  SKIP ss={stale.id} ch={stale.channel_code!r} (non-numeric)")
            continue
        cfg = ModbusTcpSensorConfig.objects.filter(
            station=stale.station, register_address=register_addr,
        ).first()
        if cfg is None:
            print(f"  WARN ss={stale.id} ch={stale.channel_code} — no TCP config with reg={register_addr}, deleting orphan")
            stale.delete()
            deleted += 1
            continue
        target = StationSensor.objects.filter(
            station=stale.station, channel_type='tcp', channel_code=cfg.channel_code,
        ).first()
        if target is None:
            print(f"  WARN ss={stale.id} -> cfg V* ({cfg.channel_code}) but no target StationSensor; deleting stale")
            stale.delete()
            deleted += 1
            continue
        src_cnt = CalculatedValue.objects.filter(source_sensor=stale).update(source_sensor=target)
        sec_cnt = CalculatedValue.objects.filter(secondary_sensor=stale).update(secondary_sensor=target)
        print(f"  ss={stale.id} ch={stale.channel_code} -> ss={target.id} ch={target.channel_code} (CV src={src_cnt} sec={sec_cnt})")
        remapped_cv += src_cnt + sec_cnt
        stale.delete()
        deleted += 1
    print(f"Done. deleted={deleted} CV_remapped={remapped_cv}")
    print("Remaining StationSensor:", StationSensor.objects.count())
