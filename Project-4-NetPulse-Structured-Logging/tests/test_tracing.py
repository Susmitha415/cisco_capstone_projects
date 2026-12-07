import io
import json

import pytest
import structlog
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import get_session
from app.db.models import Base
from app.logging_config import redact_sensitive_values
from app.main import app


@pytest.fixture
def client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'tracing.db'}", connect_args={"check_same_thread": False})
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
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_supplied_generated_and_invalid_request_ids(client):
    supplied = client.get("/health", headers={"X-Request-ID": "lab-trace-101"})
    assert supplied.status_code == 200
    assert supplied.headers["X-Request-ID"] == "lab-trace-101"

    generated = client.get("/health")
    assert generated.status_code == 200
    assert 1 <= len(generated.headers["X-Request-ID"]) <= 64

    invalid = client.get("/health", headers={"X-Request-ID": "bad value with spaces"})
    assert invalid.status_code == 200
    assert invalid.headers["X-Request-ID"] != "bad value with spaces"
    assert invalid.headers["X-Request-ID"].isalnum()


def test_json_404_warning_and_request_completion(client, caplog):
    response = client.get("/devices/unknown-404", headers={"X-Request-ID": "lab-trace-301"})
    assert response.status_code == 404
    assert response.headers["X-Request-ID"] == "lab-trace-301"
    captured = "\n".join(record.getMessage() for record in caplog.records)
    records = [json.loads(line) for line in captured.splitlines() if line.startswith("{")]
    assert '"event": "domain_error"' in captured
    assert '"level": "warning"' in captured
    assert '"timestamp"' in captured
    assert any(record.get("event") == "request_completed" and record.get("request_id") == "lab-trace-301" and record.get("status_code") == 404 for record in records)


def test_redaction_masks_fake_token_and_preserves_device_id():
    masked = redact_sensitive_values(None, None, {
        "event": "redaction_demo",
        "token": "DEMO-DO-NOT-USE",
        "device_id": "RTR-TEST",
    })
    assert masked["token"] == "***"
    assert masked["device_id"] == "RTR-TEST"
    assert "DEMO-DO-NOT-USE" not in str(masked)


def test_offline_transition_creates_one_alert_and_repeated_update_does_not_duplicate(client):
    payload = {"device_id":"RTR-401","name":"Branch Router","device_type":"router","ip_address":"192.168.10.41","status":"online"}
    registered = client.post("/devices", json=payload, headers={"X-Request-ID":"lab-trace-401"})
    assert registered.status_code == 201

    first = client.patch("/devices/RTR-401/status", json={"status":"offline"}, headers={"X-Request-ID":"lab-trace-401"})
    assert first.status_code == 200
    second = client.patch("/devices/RTR-401/status", json={"status":"offline"}, headers={"X-Request-ID":"lab-trace-401"})
    assert second.status_code == 200

    alerts = client.get("/alerts", headers={"X-Request-ID":"lab-trace-401"})
    matching = [alert for alert in alerts.json() if alert["device_id"] == "RTR-401"]
    assert len(matching) == 1
