# Project 7: NetPulse Advanced SQLite Analytics

This incremental project preserves the FastAPI API, SQLite persistence, filtering/pagination, structured logging, and simulated probe. Project 6 adds React registration plus search, status, and device-type controls while keeping summary cards tied to the full inventory.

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
python -m scripts.seed_devices
python -m scripts.seed_devices
python -m pytest -q
```

## Project 7 analytics

`GET /analytics/devices` returns device totals, online/offline counts, grouped counts by device type, total alerts, left-join alert counts including devices with zero alerts, repeated-alert devices identified with HAVING, and latest alerts selected through a correlated subquery.

The React dashboard adds CSS stacked bars for type/status distribution and cards/tables for alert totals, repeated devices, and latest alerts. Analytics values come only from the API and refresh after registration.

Start FastAPI from the project root on port 8000, then start React from `frontend/` on port 5173:

```bash
python -m uvicorn app.main:app --reload --port 8000
cd frontend
npm install
npm run build
npm run dev -- --host 127.0.0.1
```

The Vite proxy forwards `/api/devices` to `http://127.0.0.1:8000/devices`. The React page fetches full inventory for summary cards and filtered inventory for table rows. Search and status/type filters are passed as backend query parameters. Add Device posts the actual `DeviceCreate` fields and refreshes inventory after success.

Run the seed script twice to verify idempotency. The script uses stable demo names and IP addresses, inserts 15 exact sample records on the first run, and skips all 15 on the second run. It never deletes or overwrites unrelated records.

## Database and runtime

All devices and alerts are stored in `netpulse.db` by SQLAlchemy and survive Uvicorn restarts. The SQLite file is intentionally ignored by Git and must not be submitted. Tests use separate temporary SQLite files and never modify the live database.

Uvicorn is the ASGI server, while FastAPI is the ASGI application. ASGI supports async endpoints such as the simulated probe. The database repository currently uses synchronous SQLAlchemy calls in this small lab. Keep database routes synchronous when practical so SQLite work does not block the async event loop; this tradeoff is documented rather than adding a worker thread or database service. WSGI is the older synchronous server/application interface, while ASGI provides a unified interface for HTTP and async I/O.

The async probe does not inspect a real device, change status, or create an alert.

## Logging and tracing

Every HTTP response includes `X-Request-ID`. A valid supplied ID is reused; otherwise NetPulse generates a 32-character UUID hex value. The ID is bound with structlog context variables, so route, service, alert, and completion events share `request_id` without passing it through function parameters.

Application events are rendered as JSON and include stable fields such as `event`, `level`, `timestamp`, `device_id`, `status_code`, `method`, and `duration_ms`. Uvicorn startup and access lines remain plain text. Use INFO for normal workflow events, WARNING for handled domain failures, and ERROR for unexpected exceptions. Never log request bodies or credentials.

Sensitive keys named `password`, `token`, `api_key`, `authorization`, and `secret` are masked with `***` by the redaction processor. Redaction is only a last-resort safety net; developers must still avoid logging whole bodies and personal data.

`request_id` identifies one HTTP request. `device_id` identifies a business object and may appear in several events for the same request.

## API verification

Open http://127.0.0.1:8000/docs and verify:

- `GET /devices` returns the complete JSON list.
- `GET /devices?status=offline` filters offline devices.
- `GET /devices?device_type=router` filters routers.
- `GET /devices?search=Cisco` matches names and other searchable fields.
- `GET /devices?limit=5&offset=5` returns up to five records from offset 5.
- `limit=0`, `limit=101`, and `offset=-1` return HTTP 422.

The listing is sorted by `device_id`. With no limit or offset, all matches are returned; with offset only, the configured default page size is used.

## Architecture

Routes expose HTTP endpoints. The service owns business rules and depends on the `DeviceRepository` protocol. `SQLAlchemyDeviceRepository` converts ORM rows to the existing Pydantic models and stages writes through a request-scoped SQLAlchemy session. The event hook and status update share the request transaction, so the updated status and exactly one offline alert commit together. FastAPI exception handlers map domain errors to HTTP responses. Everything remains one deployable modular monolith.

## Demo alerts and cleanup

Back up `netpulse.db` before running `python -m scripts.seed_demo_alerts`. The script inserts only messages prefixed `[DEMO ALERT]`, is repeatable, and does not modify devices or existing alert rows. Repeat it to verify inserted=0 and skipped=4. To remove only demo alerts, delete rows with `message LIKE '[DEMO ALERT]%'` from a backup/restored session or by running an explicitly reviewed cleanup script. Restore the backup to undo the demonstration.

## Evidence and Git

See `evidence/README.md` for registration, duplicate handling, search/filter checks, dashboard screenshots, pytest, and npm build evidence. Commit this folder as the Project 6 baseline and record `git rev-parse HEAD` as the submission commit ID.