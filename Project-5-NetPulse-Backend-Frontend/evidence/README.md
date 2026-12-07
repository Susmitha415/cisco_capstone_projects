# Project 5 Evidence

- `seed-first.txt`: first seed run inserted 15 devices.
- `seed-second.txt`: repeat seed run inserted 0 and skipped 15.
- `devices.json`: complete live device API response.
- `devices-offline.json`, `devices-router.json`, `devices-cisco.json`: live filter/search responses.
- `devices-page.json`: limit/offset page response.
- `pagination-validation.txt`: live HTTP 422 results for limit=0, limit=101, and offset=-1.
- `pytest-output.txt`: final Python test result.
- `npm-build-output.txt`: successful Vite production build.
- `01-swagger-endpoints.png`: FastAPI Swagger endpoint view.
- `04-react-dashboard.png`: React dashboard with populated summary cards and inventory table.

Live dashboard counts after seeding: 15 total devices, 11 online, 4 offline. Invalid `limit=0`, `limit=101`, and `offset=-1` requests return HTTP 422.
