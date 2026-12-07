# Project 3: NetPulse Database Integration and Python Runtime

This separate continuation of Projects 1 and 2 preserves the modular FastAPI device API, repository protocol, summary, centralized domain errors, offline-transition alert, and simulated probe. Project 3 replaces in-memory storage with persistent SQLAlchemy and SQLite storage.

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

## Swagger walkthrough

Start with an empty `netpulse.db`. Register the following devices using `POST /devices` (both should return 201):

```json
{"device_id":"RTR-101","name":"Branch Router","device_type":"router","ip_address":"192.168.10.1","status":"online"}
```

```json
{"device_id":"SW-102","name":"Floor Switch","device_type":"switch","ip_address":"192.168.10.2","status":"online"}
```

`GET /devices/summary` returns two devices, two online, zero offline, and sorted types `router` and `switch`. In `PATCH /devices/{device_id}/status`, use `RTR-101` and `{"status":"offline"}` twice. The summary now has one online and one offline device, and `GET /alerts` contains exactly one alert. `GET /devices/RTR-101/probe` returns a simulated result without changing status or alerts. A duplicate registration returns 409, a missing device returns 404, and invalid input returns 422.

## Architecture

Routes expose HTTP endpoints. The service owns business rules and depends on the `DeviceRepository` protocol. `SQLAlchemyDeviceRepository` converts ORM rows to the existing Pydantic models and stages writes through a request-scoped SQLAlchemy session. The event hook and status update share the request transaction, so the updated status and exactly one offline alert commit together. FastAPI exception handlers map domain errors to HTTP responses. Everything remains one deployable modular monolith.

## Evidence and Git

See `evidence/README.md` for the captured workflow, tests, and async demo. This folder can be added to the same repository as the other numbered projects. No commit ID is included until the work is committed in the intended repository; use `git rev-parse HEAD` after committing to record it.