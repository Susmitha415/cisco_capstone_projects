# Employee Portal Evidence

- `login-preview.png`: styled sign-in screen from the running local preview.
- `login-mobile.png`: responsive sign-in screen at mobile width.
- `checks-and-tests.txt`: Django system check and the 7 auth/CRUD tests.

The preview currently uses the dedicated SQLite test settings because MySQL is not installed/running in this environment. Visiting a protected employee route redirects to sign-in. No demo user or password was created. Enter your own credentials in the terminal's waiting `createsuperuser` prompt to access authenticated pages; use the MySQL setup in the project README for a real MySQL-backed run.
