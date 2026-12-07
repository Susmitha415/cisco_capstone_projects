# Project 7 Evidence

- `01-swagger-analytics.png`: Swagger view including `/analytics/devices`.
- `02-react-analytics-dashboard.png`: React device distribution and alert analytics.
- `analytics-response.json`: live analytics JSON response.
- `query-plan.txt`: SQLite EXPLAIN QUERY PLAN findings.
- `seed-devices-first.txt`, `seed-devices-second.txt`: device seed repeatability.
- `demo-alert-seed-first.txt`, `demo-alert-seed-second.txt`: demo alert repeatability.
- `netpulse.db.backup-before-alert-seed`: database backup created before demo alert writes.
- `pytest-output.txt`: passing pytest output.
- `npm-build-output.txt`: successful React production build.
- `NetPulse_HandsOn07_Source.zip`: source-only archive outside `netpulse.db`, virtual environments, dependencies, and build output.

The SQL implementation uses COUNT and GROUP BY for device/status/type totals, LEFT OUTER JOIN for alert counts including zero-alert devices, INNER JOIN plus HAVING for repeated devices, and a correlated latest-timestamp subquery for latest alerts.
