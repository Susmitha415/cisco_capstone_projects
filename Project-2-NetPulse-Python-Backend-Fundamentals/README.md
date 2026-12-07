# Project 2: NetPulse Python Backend Fundamentals

This separate continuation of Project 1 preserves its modular, in-memory FastAPI device API and offline-transition alert. Project 2 adds a repository protocol, a collection-based summary, centralized domain error handlers, and a simulated asynchronous probe. It does not contact real devices or use a database.

## Setup and run

Requires Python 3.11 or later. Run from this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Open http://127.0.0.1:8001/docs. Swagger UI 5.36.0 assets and their license are included locally in `app/static`. To use another port, replace `8001` in the command and URL.

```bash
python -m pytest -q
python -m examples.async_probe_demo
```

All devices and alerts are stored in memory and **reset whenever the server process restarts**. The simulation always reports reachable after an async wait; it does not inspect a real device, change status, or create an alert. The demo compares three sequential waits with three concurrent waits; timings vary by machine.

## Swagger walkthrough

Start with a freshly restarted server. Register the following devices using `POST /devices` (both should return 201):

```json
{"device_id":"RTR-101","name":"Branch Router","device_type":"router","ip_address":"192.168.10.1","status":"online"}
```

```json
{"device_id":"SW-102","name":"Floor Switch","device_type":"switch","ip_address":"192.168.10.2","status":"online"}
```

`GET /devices/summary` returns two devices, two online, zero offline, and sorted types `router` and `switch`. In `PATCH /devices/{device_id}/status`, use `RTR-101` and `{"status":"offline"}` twice. The summary now has one online and one offline device, and `GET /alerts` contains exactly one alert. `GET /devices/RTR-101/probe` returns a simulated result without changing status or alerts. A duplicate registration returns 409, a missing device returns 404, and invalid input returns 422.

## Architecture

Routes expose HTTP endpoints. The service owns business rules and depends on the `DeviceRepository` protocol; the existing repository owns in-memory collections and returns copies. The event hook stores UTC-stamped offline-transition alerts through the protocol. FastAPI exception handlers map domain errors to HTTP responses. The probe is an independent async simulation shared by the API and demo. Everything remains one deployable modular monolith.

## Evidence and Git

See `evidence/README.md` for the captured workflow, tests, and async demo. This folder can be added to the same repository as the other numbered projects. No commit ID is included until the work is committed in the intended repository; use `git rev-parse HEAD` after committing to record it.