import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.models import AlertRow, Base, DeviceRow
from app.models import AlertResponse, DeviceCreate, StatusUpdate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService


@pytest.fixture
def session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'isolated.db'}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    db_session = SessionLocal()
    yield db_session
    db_session.close()
    engine.dispose()


def make_device(status="online"):
    return DeviceCreate(device_id="RTR-101", name="Branch Router", device_type="router", ip_address="192.168.10.1", status=status)


def test_crud_duplicate_missing_and_summary(session):
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    service.register(make_device())
    session.commit()
    assert service.get("RTR-101").status == "online"
    assert service.get_device_summary().total_devices == 1
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
    service.update_status("RTR-101", StatusUpdate(status="offline"))
    session.commit()
    assert service.get("RTR-101").status == "offline"


def test_one_alert_then_repeat_and_persistence(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'persistence.db'}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

    with SessionLocal() as first:
        service = DeviceService(SQLAlchemyDeviceRepository(first))
        service.register(make_device())
        first.commit()
        service.update_status("RTR-101", StatusUpdate(status="offline"))
        first.commit()
        service.update_status("RTR-101", StatusUpdate(status="offline"))
        first.commit()
        assert len(service.repository.list_alerts()) == 1

    with SessionLocal() as second:
        repository = SQLAlchemyDeviceRepository(second)
        assert repository.get_device("RTR-101").status == "offline"
        assert len(repository.list_alerts()) == 1

    engine.dispose()


def test_initial_offline_has_no_alert(session):
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    service.register(make_device("offline"))
    session.commit()
    assert service.repository.list_alerts() == []


def test_rollback_after_staged_status_and_alert(session):
    repository = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repository)
    service.register(make_device())
    session.commit()

    try:
        row = session.get(DeviceRow, "RTR-101")
        row.status = "offline"
        session.add(AlertRow(
            device_id="RTR-101",
            message="Device RTR-101 went offline.",
            timestamp=AlertResponse(
                device_id="RTR-101",
                message="Device RTR-101 went offline.",
                timestamp=__import__("datetime").datetime.now(__import__("datetime").timezone.utc),
            ).timestamp,
        ))
        session.flush()
        raise RuntimeError("deliberate test failure")
    except RuntimeError:
        session.rollback()

    assert session.get(DeviceRow, "RTR-101").status == "online"
    assert session.scalars(__import__("sqlalchemy").select(AlertRow)).all() == []


def test_probe_is_unchanged_by_database(session):
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    service.register(make_device())
    session.commit()
    before = session.get(DeviceRow, "RTR-101").status
    import asyncio
    from app.services.probe import simulate_device_probe
    result = asyncio.run(simulate_device_probe("RTR-101"))
    assert result == {"device_id":"RTR-101","reachable":True,"simulated":True}
    assert session.get(DeviceRow, "RTR-101").status == before
