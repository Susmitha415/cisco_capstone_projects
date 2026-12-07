# Project 8 Evidence

- `01-django-dashboard.png`: live dashboard with 15 devices, 11 online, 4 offline, 5 locations.
- `03-device-filter.png`: server-side Offline + Router filter showing RTR-102 and RTR-105.
- `04-empty-filter.png`: safe empty inventory state for a search with no matches.
- `05-django-admin-login.png`: Django Admin login page; no password or superuser credentials were used or committed.
- `django-check.txt`: Django system-check output.
- `django-test.txt`: 6 passing devices tests.
- `seed-first.txt` and `seed-second.txt`: idempotent seed command outputs.

The actual database remains independent and contains no previous FastAPI/React data. Create a superuser interactively to inspect Device CRUD in Django Admin.
