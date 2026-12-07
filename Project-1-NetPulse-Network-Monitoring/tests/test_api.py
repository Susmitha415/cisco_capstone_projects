from fastapi.testclient import TestClient

from app.main import app
from app.routes import devices
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService


def test_api_contract(monkeypatch):
    repository = InMemoryDeviceRepository()
    monkeypatch.setattr(devices, "repository", repository)
    monkeypatch.setattr(devices, "service", DeviceService(repository))
    client = TestClient(app)
    payload = {"device_id": "RTR-101", "name": "Branch Router", "device_type": "router",
               "ip_address": "192.168.10.1", "status": "online"}

    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/devices").json() == []
    assert client.post("/devices", json={**payload, "ip_address": "not-an-ip"}).status_code == 422
    assert client.post("/devices", json={**payload, "device_type": "unknown"}).status_code == 422
    assert client.post("/devices", json=payload).status_code == 201
    assert client.post("/devices", json=payload).status_code == 409
    assert client.get("/devices/RTR-101").json()["status"] == "online"
    assert client.get("/devices/missing").status_code == 404
    assert client.patch("/devices/missing/status", json={"status": "offline"}).status_code == 404
    assert client.patch("/devices/RTR-101/status", json={"status": "invalid"}).status_code == 422
    for _ in range(2):
        response = client.patch("/devices/RTR-101/status", json={"status": "offline"})
        assert response.status_code == 200
        assert response.json()["status"] == "offline"
    assert len(client.get("/alerts").json()) == 1
    paths = client.get("/openapi.json").json()["paths"]
    assert sum(len(methods) for methods in paths.values()) == 6
    assert "409" in paths["/devices"]["post"]["responses"]
    assert "404" in paths["/devices/{device_id}"]["get"]["responses"]