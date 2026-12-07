import pytest

from app.models import DeviceCreate, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService


@pytest.fixture
def service():
    return DeviceService(InMemoryDeviceRepository())


def make_device(status="online"):
    return DeviceCreate(device_id="RTR-101", name="Branch Router", device_type="router",
                        ip_address="192.168.10.1", status=status)


def test_registration_and_lookup(service):
    device = service.register(make_device())
    assert device.status == "online"
    assert service.get("RTR-101") == device
    assert service.list() == [device]


def test_duplicate_registration(service):
    service.register(make_device())
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())


def test_missing_device(service):
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", StatusUpdate(status="offline"))


def test_initial_offline_registration_has_no_alert(service):
    service.register(make_device("offline"))
    assert service.repository.list_alerts() == []


def test_offline_transition_and_repeated_update(service):
    service.register(make_device())
    assert service.update_status("RTR-101", StatusUpdate(status="offline")).status == "offline"
    alerts = service.repository.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"
    assert alerts[0].timestamp.utcoffset().total_seconds() == 0
    service.update_status("RTR-101", StatusUpdate(status="offline"))
    assert service.repository.list_alerts() == alerts
    service.update_status("RTR-101", StatusUpdate(status="online"))
    service.update_status("RTR-101", StatusUpdate(status="offline"))
    assert len(service.repository.list_alerts()) == 2


def test_repository_returns_copies(service):
    device = service.register(make_device())
    device.name = "Changed"
    assert service.get("RTR-101").name == "Branch Router"
    service.update_status("RTR-101", StatusUpdate(status="offline"))
    alert = service.repository.list_alerts()[0]
    alert.message = "Changed"
    assert service.repository.list_alerts()[0].message != "Changed"


def test_empty_summary(service):
    assert service.get_device_summary().model_dump() == {
        "total_devices": 0, "online_count": 0, "offline_count": 0, "device_types": []
    }


def test_filtered_sorted_and_paginated_listing(service):
    service.register(make_device())
    service.register(DeviceCreate(device_id="SW-102", name="Cisco-Edge-Switch-01", device_type="switch",
                                  ip_address="10.20.60.21", status="offline"))
    service.register(DeviceCreate(device_id="SVR-103", name="App-Server-01", device_type="server",
                                  ip_address="172.16.60.31", status="online"))
    assert [device.device_id for device in service.list_filtered(status="offline")] == ["SW-102"]
    assert [device.device_id for device in service.list_filtered(search="Cisco")] == ["SW-102"]
    assert [device.device_id for device in service.list_filtered(limit=2, offset=1)] == ["SVR-103", "SW-102"]


def test_populated_summary_has_sorted_unique_types(service):
    service.register(make_device())
    service.register(DeviceCreate(device_id="SW-102", name="Floor Switch", device_type="switch",
                                  ip_address="192.168.10.2", status="offline"))
    service.register(DeviceCreate(device_id="RTR-103", name="Second Router", device_type="router",
                                  ip_address="192.168.10.3"))
    assert service.get_device_summary().model_dump() == {
        "total_devices": 3, "online_count": 2, "offline_count": 1,
        "device_types": ["router", "switch"]
    }