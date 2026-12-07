from sqlalchemy import select

from app.db.database import SessionLocal, engine
from app.db.models import Base, DeviceRow


SEED_ROWS = [
    ("DEMO-ROUTER-01", "Cisco-Core-Router-01", "router", "192.168.60.11", "online"),
    ("DEMO-ROUTER-02", "Branch-Router-02", "router", "192.168.60.12", "offline"),
    ("DEMO-ROUTER-03", "Office-Router-03", "router", "192.168.60.13", "online"),
    ("DEMO-ROUTER-04", "Edge-Router-04", "router", "192.168.60.14", "online"),
    ("DEMO-ROUTER-05", "Lab-Router-05", "router", "192.168.60.15", "offline"),
    ("DEMO-SWITCH-01", "Cisco-Edge-Switch-01", "switch", "10.20.60.21", "online"),
    ("DEMO-SWITCH-02", "Floor-Switch-02", "switch", "10.20.60.22", "online"),
    ("DEMO-SWITCH-03", "Branch-Switch-03", "switch", "10.20.60.23", "offline"),
    ("DEMO-SWITCH-04", "Lab-Switch-04", "switch", "10.20.60.24", "online"),
    ("DEMO-SWITCH-05", "Access-Switch-05", "switch", "10.20.60.25", "online"),
    ("DEMO-SERVER-01", "App-Server-01", "server", "172.16.60.31", "online"),
    ("DEMO-SERVER-02", "Database-Server-02", "server", "172.16.60.32", "online"),
    ("DEMO-SERVER-03", "Backup-Server-03", "server", "172.16.60.33", "offline"),
    ("DEMO-SERVER-04", "File-Server-04", "server", "172.16.60.34", "online"),
    ("DEMO-SERVER-05", "Monitoring-Server-05", "server", "172.16.60.35", "online"),
]


def main():
    Base.metadata.create_all(engine)
    inserted = 0
    skipped = 0

    with SessionLocal() as session:
        for device_id, name, device_type, ip_address, desired_status in SEED_ROWS:
            existing = session.scalar(
                select(DeviceRow).where((DeviceRow.name == name) | (DeviceRow.ip_address == ip_address))
            )
            if existing:
                skipped += 1
                continue

            session.add(DeviceRow(
                device_id=device_id,
                name=name,
                device_type=device_type,
                ip_address=ip_address,
                status=desired_status,
            ))
            inserted += 1

        session.commit()

    print(f"Inserted: {inserted}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    main()
