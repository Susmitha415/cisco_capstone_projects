from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil

from sqlalchemy import select

from app.db.database import SessionLocal, engine
from app.db.models import AlertRow, Base, DeviceRow

DEMO_PREFIX = "[DEMO ALERT]"


def main():
    Base.metadata.create_all(engine)
    database_path = Path("netpulse.db")
    if database_path.exists():
        backup_path = database_path.with_name("netpulse.db.backup-before-alert-seed")
        shutil.copy2(database_path, backup_path)
        print(f"Backup: {backup_path}")

    inserted = 0
    skipped = 0
    with SessionLocal() as session:
        devices = session.scalars(select(DeviceRow).order_by(DeviceRow.device_id)).all()
        if not devices:
            print("Inserted: 0")
            print("Skipped: 0")
            print("No existing devices; demo alerts not created")
            return

        repeat_device = devices[0]
        targets = [repeat_device]
        if len(devices) > 1:
            targets.append(devices[1])

        base_time = datetime.now(timezone.utc).replace(microsecond=0)
        candidates = [
            (repeat_device.device_id, f"{DEMO_PREFIX} Link latency check", base_time),
            (repeat_device.device_id, f"{DEMO_PREFIX} Packet loss check", base_time - timedelta(minutes=5)),
        ]
        if len(targets) > 1:
            candidates.append((targets[1].device_id, f"{DEMO_PREFIX} Availability check", base_time - timedelta(minutes=10)))
        candidates.append((targets[0].device_id, f"{DEMO_PREFIX} Interface status check", base_time - timedelta(minutes=15)))

        for device_id, message, timestamp in candidates:
            existing = session.scalar(select(AlertRow).where(
                AlertRow.device_id == device_id,
                AlertRow.message == message,
            ))
            if existing:
                skipped += 1
                continue
            session.add(AlertRow(device_id=device_id, message=message, timestamp=timestamp))
            inserted += 1

        session.commit()

    print(f"Inserted: {inserted}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    main()
