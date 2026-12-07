# Project 1: NetPulse Network Monitoring Architecture

A small FastAPI modular monolith for registering devices, updating their status, and recording offline-transition alerts. This exercise does not ping devices or use a database. All data is in memory and disappears when the server restarts; it is not a production monitoring system.

## Setup and run

Requires Python 3.10 or later. Run from this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for Swagger UI, http://127.0.0.1:8000/openapi.json for the generated API specification, and http://127.0.0.1:8000/health for the health check. FastAPI generates the OpenAPI specification from route declarations, response codes, and Pydantic models.

Swagger UI 5.36.0 assets are bundled in `app/static` so the documentation works without a browser connection to a CDN. Their license is included in that folder.

```bash
python -m pytest -q
```

## Swagger walkthrough

Start with a freshly restarted server. In `POST /devices`, select **Try it out**, enter the following and execute. Expect HTTP 201.

```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

In `PATCH /devices/{device_id}/status`, enter `RTR-101` and submit `{ "status": "offline" }` twice. Both requests return HTTP 200. `GET /alerts` returns exactly one alert. Registering `RTR-101` again returns HTTP 409. Restart the server to clear the data, or use a different ID.

## Architecture

- **Routes** validate HTTP requests using models, expose endpoints, and translate service errors into HTTP 404 or 409.
- **Service** enforces uniqueness and detects online-to-offline transitions without HTTP or storage implementation details.
- **Repository** owns the in-memory device dictionary and alert list, returning copies to callers.
- **Events** create UTC-stamped offline alerts and save them through the repository.

All layers run together as one deployable application, making this a modular monolith. A future database repository can implement the same methods and be supplied to `DeviceService` without changing its business rules; persistence and transactional concurrency would need separate design and testing.

## Submission evidence

See the `evidence` folder for screenshots of the six Swagger endpoints, successful registration, the alert after two offline updates, and passing pytest output. This architecture section provides the required layer explanation. Screenshots are a point-in-time demonstration; rerun the walkthrough and tests to reproduce them.