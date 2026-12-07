import json
import socket
import threading
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest
import uvicorn

from app.main import app
from app.repositories.device_repository import InMemoryDeviceRepository
from app.routes import devices
from app.services.device_service import DeviceService


@pytest.fixture
def api(monkeypatch):
    repository = InMemoryDeviceRepository()
    monkeypatch.setattr(devices, "repository", repository)
    monkeypatch.setattr(devices, "service", DeviceService(repository))
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(("127.0.0.1", 0))
    listener.listen(128)
    port = listener.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, log_level="error", lifespan="off"))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    deadline = time.monotonic() + 5
    while not server.started and thread.is_alive() and time.monotonic() < deadline:
        time.sleep(0.01)
    if not server.started:
        server.should_exit = True
        thread.join(timeout=5)
        listener.close()
        pytest.fail("API server did not start")
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=5)
    listener.close()
    assert not thread.is_alive()


def request(base_url, path, method="GET", payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = Request(base_url + path, data=body, headers=headers, method=method)
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        return response.status, json.load(response)


def test_api_workflow(api):
    router = {"device_id": "RTR-101", "name": "Branch Router", "device_type": "router",
              "ip_address": "192.168.10.1", "status": "online"}
    switch = {"device_id": "SW-102", "name": "Floor Switch", "device_type": "switch",
              "ip_address": "192.168.10.2", "status": "online"}
    assert request(api, "/health") == (200, {"status": "ok"})
    assert request(api, "/devices") == (200, [])
    assert request(api, "/devices", "POST", {**router, "ip_address": "invalid"})[0] == 422
    assert request(api, "/devices", "POST", {**router, "device_type": "unknown"})[0] == 422
    assert request(api, "/devices", "POST", router)[0] == 201
    assert request(api, "/devices", "POST", switch)[0] == 201
    assert request(api, "/devices", "POST", router) == (409, {"detail": "Device ID already exists"})
    assert request(api, "/devices/missing") == (404, {"detail": "Device not found"})
    assert request(api, "/devices/missing/probe")[0] == 404
    assert request(api, "/devices/missing/status", "PATCH", {"status": "offline"})[0] == 404
    assert request(api, "/devices/RTR-101/status", "PATCH", {"status": "invalid"})[0] == 422
    assert request(api, "/devices/summary") == (200, {
        "total_devices": 2, "online_count": 2, "offline_count": 0,
        "device_types": ["router", "switch"]
    })
    for _ in range(2):
        status, device = request(api, "/devices/RTR-101/status", "PATCH", {"status": "offline"})
        assert status == 200 and device["status"] == "offline"
    assert request(api, "/devices/summary")[1]["offline_count"] == 1
    alerts = request(api, "/alerts")[1]
    assert len(alerts) == 1 and alerts[0]["device_id"] == "RTR-101"
    assert request(api, "/devices/RTR-101/probe") == (200, {
        "device_id": "RTR-101", "reachable": True, "simulated": True
    })
    assert request(api, "/devices/RTR-101")[1]["status"] == "offline"
    assert request(api, "/alerts")[1] == alerts
    paths = request(api, "/openapi.json")[1]["paths"]
    assert sum(len(methods) for methods in paths.values()) == 8
    assert "409" in paths["/devices"]["post"]["responses"]
    assert "404" in paths["/devices/{device_id}"]["get"]["responses"]