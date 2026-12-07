from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import Base, DeviceRow


def main():
    engine = create_engine("sqlite:///./crud_demo.db")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        existing = session.scalar(select(DeviceRow).where(DeviceRow.device_id == "DEMO-DELETE"))
        if existing:
            session.delete(existing)

        device = DeviceRow(
            device_id="DEMO-DELETE",
            name="Delete Demo",
            device_type="server",
            ip_address="192.168.10.9",
            status="online",
        )
        session.add(device)
        session.commit()
        print("Create: added DEMO-DELETE")

        loaded = session.get(DeviceRow, "DEMO-DELETE")
        print(f"Read: {loaded.device_id} / {loaded.status}")

        loaded.status = "offline"
        session.commit()
        print("Update: DEMO-DELETE changed to offline")

        loaded = session.get(DeviceRow, "DEMO-DELETE")
        session.delete(loaded)
        session.commit()
        print("Delete: removed DEMO-DELETE")

    print("CRUD demonstration complete; no public DELETE endpoint was added.")


if __name__ == "__main__":
    main()
