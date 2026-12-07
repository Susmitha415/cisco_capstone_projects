# Project 2 Evidence

Captured from the running Project 2 application and commands in this folder:

- `01-swagger-endpoints.png`: eight Swagger operations, including summary and probe.
- `02-router-registration.png` and `03-switch-registration.png`: HTTP 201 responses for the two devices.
- `04-summary-before.png`: both devices online, with sorted device types.
- `05-offline-update.png`: router offline after the repeated status update.
- `06-summary-after.png`: one online and one offline device.
- `07-single-alert.png`: one alert after both offline updates.
- `08-simulated-probe.png`: simulated probe response for the router.
- `09-async-demo.png` and `async-demo-output.txt`: actual sequential and concurrent demo output.
- `10-pytest.png` and `pytest-output.txt`: actual passing test output.

The probe was also checked to leave the router offline and the alert count at one. After the server was restarted, the summary reported zero devices and the alerts list was empty. These outputs and screenshots are a point-in-time demonstration; follow the project README to reproduce them.

The workspace has not been committed to a Git repository, so no commit ID is available yet. Record `git rev-parse HEAD` after committing to the intended repository.