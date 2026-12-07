# Project 3 Evidence

- `01-swagger-endpoints.png`: Swagger UI showing the original, summary, and probe operations.
- `02-persisted-devices.png`: RTR-101 offline and SW-102 online from SQLite.
- `03-persisted-summary.png`: two devices, one online, one offline, and sorted types.
- `04-single-alert.png`: exactly one RTR-101 offline alert.
- `05-simulated-probe.png`: optional Swagger probe capture; `probe-result.txt` contains the successful live HTTP response.
- `06-pytest.png` and `pytest-output.txt`: complete passing test suite output.
- `07-crud-demo.png` and `sqlite-crud-output.txt`: create, read, update, and delete output.
- `sqlite-crud-output.txt`: create, read, update, and delete demonstration.
- `probe-result.txt`: live probe and pre/post probe status.
- `restart-result.txt`: devices and alerts after Uvicorn restart.

The live workflow used a fresh `netpulse.db`, registered RTR-101 and SW-102, changed RTR-101 offline twice, and produced exactly one alert. The probe returned `reachable=true` and `simulated=true` without changing status or alerts. Restarting Uvicorn preserved both devices and the single alert.
