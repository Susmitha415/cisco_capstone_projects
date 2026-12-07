from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import get_session
from app.db.models import AlertRow, Base, DeviceRow
from app.main import app
from app.repositories.analytics_repository import AnalyticsRepository


@pytest.fixture
def session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'analytics.db'}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    db_session = SessionLocal()
    yield db_session
    db_session.close()
    engine.dispose()


def test_empty_analytics(session):
    result = AnalyticsRepository(session).get_device_analytics()
    assert result.total_devices == 0
    assert result.online_devices == 0
    assert result.offline_devices == 0
    assert result.counts_by_type == []
    assert result.total_alerts == 0
    assert result.alert_counts_per_device == []
    assert result.repeated_alert_devices == []
    assert result.latest_alerts == []


def test_grouped_join_having_and_latest_alert(session):
    now = datetime.now(timezone.utc)
    session.add_all([
        DeviceRow(device_id="RTR-103", name="Repeated Router", device_type="router", ip_address="192.168.70.103", status="offline"),
        DeviceRow(device_id="SW-104", name="Quiet Switch", device_type="switch", ip_address="192.168.70.104", status="online"),
    ])
    session.add_all([
        AlertRow(device_id="RTR-103", message="[DEMO ALERT] One", timestamp=now - timedelta(minutes=20)),
        AlertRow(device_id="RTR-103", message="[DEMO ALERT] Two", timestamp=now),
        AlertRow(device_id="RTR-103", message="[DEMO ALERT] Three", timestamp=now - timedelta(minutes=10)),
    ])
    session.commit()

    result = AnalyticsRepository(session).get_device_analytics()
    assert result.total_devices == 2
    assert result.offline_devices == 1
    assert result.online_devices == 1
    assert result.total_alerts == 3
    assert {item.device_type: (item.online, item.offline) for item in result.counts_by_type} == {
        "router": (0, 1),
        "switch": (1, 0),
    }
    assert any(item.device_id == "RTR-103" and item.alert_count == 3 for item in result.alert_counts_per_device)
    assert any(item.device_id == "SW-104" and item.alert_count == 0 for item in result.alert_counts_per_device)
    assert len(result.repeated_alert_devices) == 1
    assert result.repeated_alert_devices[0].device_id == "RTR-103"
    assert result.latest_alerts[0].device_id == "RTR-103"
    assert result.latest_alerts[0].name == "Repeated Router"


def test_analytics_endpoint(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'endpoint.db'}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

    def override_get_session():
        session = SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(app) as client:
            response = client.get("/analytics/devices")
            assert response.status_code == 200
            assert response.json()["total_devices"] == 0
            assert response.json()["latest_alerts"] == []
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
