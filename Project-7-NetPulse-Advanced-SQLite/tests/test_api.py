import json
import socket
import threading
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest
import uvicorn
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.models import Base
from app.db.database import get_session
from app.main import app


@pytest.fixture
def api(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

    def temporary_session():
        session = SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_session] = temporary_session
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
        pytest.fail("API server did not start")
    yield f"http://127.0.0.1:{port}", engine
    server.should_exit = True
    thread.join(timeout=5)
    listener.close()
    app.dependency_overrides.clear()
    engine.dispose()


def request(base_url, path, method="GET", payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if body else {}
    req = Request(base_url + path, data=body, headers=headers, method=method)
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        return response.status, json.load(response)


def test_sqlite_api_workflow(api):
    base_url, engine = api
    router = {"device_id":"RTR-101","name":"Branch Router","device_type":"router","ip_address":"192.168.10.1","status":"online"}
    switch = {"device_id":"SW-102","name":"Floor Switch","device_type":"switch","ip_address":"192.168.10.2","status":"online"}
    assert request(base_url, "/health") == (200, {"status":"ok"})
    assert request(base_url, "/devices", "POST", router)[0] == 201
    assert request(base_url, "/devices", "POST", switch)[0] == 201
    assert request(base_url, "/devices", "POST", router)[0] == 409
    assert request(base_url, "/devices/missing")[0] == 404
    assert request(base_url, "/devices/summary") == (200, {"total_devices":2,"online_count":2,"offline_count":0,"device_types":["router","switch"]})
    for _ in range(2):
        assert request(base_url, "/devices/RTR-101/status", "PATCH", {"status":"offline"})[1]["status"] == "offline"
    assert request(base_url, "/alerts")[1].__len__() == 1
    assert request(base_url, "/devices/RTR-101/probe") == (200, {"device_id":"RTR-101","reachable":True,"simulated":True})
    assert request(base_url, "/devices/RTR-101")[1]["status"] == "offline"
