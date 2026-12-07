# Employee Management System

A separate Django employee portal with authenticated access, MySQL persistence, employee CRUD, search, and department/status filters. There is no public registration route: create authorized accounts through Django's interactive superuser command or the Django Admin.

## Requirements

- Python 3.10+
- MySQL 8+ and a database/user configured for the app
- Node.js is not required; the UI is server-rendered Django templates

## Configure and run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Set a private `DJANGO_SECRET_KEY` and the `MYSQL_*` connection values in `.env`, then load them into the shell (or export them through your process manager):

Provision a dedicated local database account in MySQL with least privilege (replace the placeholder password with a private value):

```sql
CREATE DATABASE employee_portal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'employee_app'@'localhost' IDENTIFIED BY 'REPLACE_WITH_A_PRIVATE_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES ON employee_portal.* TO 'employee_app'@'localhost';
```

```bash
set -a
source .env
set +a
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/accounts/login/. Employee pages redirect unauthenticated visitors to sign-in. There is no open account registration. Django Admin is available at `/admin/` for authorized staff.

## Features

- Dashboard counts for total, active, and inactive employees
- Employee create, view, update, and POST-confirmed delete
- Search by employee ID, name, or email
- Filter by department and active status
- Password hashing and session authentication from Django; CSRF protection on forms; secure cookie settings enabled when `DJANGO_DEBUG=false`

## Test

Tests use a dedicated in-memory SQLite database and do not require or modify the MySQL database:

```bash
DJANGO_SETTINGS_MODULE=employee_portal.test_settings python manage.py test employees
```

The configured runtime database is MySQL; use a least-privilege MySQL account. Never commit `.env`, passwords, or production secrets.

## Local preview without MySQL

If MySQL is not installed locally, the production settings do not fall back silently. For a UI-only preview, explicitly use the test settings and their ignored local SQLite database:

```bash
DJANGO_SETTINGS_MODULE=employee_portal.test_settings python manage.py migrate
DJANGO_SETTINGS_MODULE=employee_portal.test_settings python manage.py createsuperuser
DJANGO_SETTINGS_MODULE=employee_portal.test_settings python manage.py runserver 127.0.0.1:8000
```

This preview database is not MySQL and is not suitable for deployment. Configure MySQL and use the standard commands above for the actual backend.