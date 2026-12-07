# Project 8: NetPulse Django Fundamentals and Admin

This is an independent Django implementation of the NetPulse scenario. It does not use FastAPI, React, DRF, or any previous SQLite database.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py test devices
python manage.py runserver 127.0.0.1:8085
```

Open http://127.0.0.1:8085/. The Django Admin is at http://127.0.0.1:8085/admin/.

## Django MTV flow

A browser request reaches `netpulse_django/urls.py`, calls a view in `devices/views.py`, and the view queries `Device` through the Django ORM. The result is rendered by an inherited template from `templates/` and returned to the browser. Django ORM expressions map to parameterized SQL against the independent `db.sqlite3` database.

## Admin and migrations

Create an interactive superuser without storing credentials in source:

```bash
python manage.py createsuperuser
```

The Device model provides unique device IDs, type/status choices, IP validation, location, and `created_at`. Migrations are under `devices/migrations/`.

## Seed data

```bash
python manage.py seed_devices
python manage.py seed_devices
```

The command uses `get_or_create(device_id=...)`, so the second run creates 0 records. A fresh database contains 15 devices, 11 online, 4 offline, and 5 locations.

Useful shell checks:

```bash
python manage.py shell
Device.objects.all()
Device.objects.count()
Device.objects.filter(status='Online')
Device.objects.filter(device_type='Router')
Device.objects.filter(location='Chennai')
Device.objects.filter(device_name__icontains='Router')
```

## Evidence

See `evidence/README.md` for dashboard, inventory/filter, Admin-login, test, and seed command evidence. Live credentials and passwords are never committed.
