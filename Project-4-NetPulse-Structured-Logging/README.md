# Project 4: NetPulse Structured Logging and Request Tracing

This separate continuation of Project 3 preserves the FastAPI API, SQLite persistence, repository protocol, summary, centralized domain errors, offline alert rule, and simulated probe. Project 4 adds structlog JSON events and a single safe request correlation ID at the HTTP boundary.

## Setup and run

Requires Python 3.11 or later. Run from this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open http://127.0.0.1:8000/docs. Swagger UI 5.36.0 assets and their license are included locally in `app/static`.

```bash
python -m pytest -q
python -m examples.sqlite_crud_demo
```

## Database and runtime

All devices and alerts are stored in `netpulse.db` by SQLAlchemy and survive Uvicorn restarts. The SQLite file is intentionally ignored by Git and must not be submitted. Tests use separate temporary SQLite files and never modify the live database.

Uvicorn is the ASGI server, while FastAPI is the ASGI application. ASGI supports async endpoints such as the simulated probe. The database repository currently uses synchronous SQLAlchemy calls in this small lab. Keep database routes synchronous when practical so SQLite work does not block the async event loop; this tradeoff is documented rather than adding a worker thread or database service. WSGI is the older synchronous server/application interface, while ASGI provides a unified interface for HTTP and async I/O.

The async probe does not inspect a real device, change status, or create an alert.

## Logging and tracing

Every HTTP response includes `X-Request-ID`. A valid supplied ID is reused; otherwise NetPulse generates a 32-character UUID hex value. The ID is bound with structlog context variables, so route, service, alert, and completion events share `request_id` without passing it through function parameters.

Application events are rendered as JSON and include stable fields such as `event`, `level`, `timestamp`, `device_id`, `status_code`, `method`, and `duration_ms`. Uvicorn startup and access lines remain plain text. Use INFO for normal workflow events, WARNING for handled domain failures, and ERROR for unexpected exceptions. Never log request bodies or credentials.

Sensitive keys named `password`, `token`, `api_key`, `authorization`, and `secret` are masked with `***` by the redaction processor. Redaction is only a last-resort safety net; developers must still avoid logging whole bodies and personal data.

`request_id` identifies one HTTP request. `device_id` identifies a business object and may appear in several events for the same request.

## Swagger walkthrough

Start Uvicorn, open Swagger, and use a fresh ID. For custom request IDs, use a terminal header instead of relying on Swagger:

```json
{"device_id":"RTR-401","name":"Branch Router","device_type":"router","ip_address":"192.168.10.41","status":"online"}
```

Register RTR-401, then PATCH it with `{"status":"offline"}` twice using `X-Request-ID: lab-trace-401`. The PATCH response includes the same request ID. `GET /alerts` contains exactly one alert for RTR-401, repeated offline creates no second alert, and the probe remains non-mutating.

Capture the matching JSON events for `device_status_changed`, `offline_alert_created`, and `request_completed`.

## Architecture

Routes expose HTTP endpoints. The service owns business rules and depends on the `DeviceRepository` protocol. `SQLAlchemyDeviceRepository` converts ORM rows to the existing Pydantic models and stages writes through a request-scoped SQLAlchemy session. The event hook and status update share the request transaction, so the updated status and exactly one offline alert commit together. FastAPI exception handlers map domain errors to HTTP responses. Everything remains one deployable modular monolith.

## Evidence and Git

See `evidence/README.md` for Swagger, response-header, JSON trace, redaction, test, and alert evidence. Commit this folder as the Project 4 baseline and record `git rev-parse HEAD` as the submission commit ID.