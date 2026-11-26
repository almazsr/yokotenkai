# acme-platform

Monorepo of Python services. **All timestamps are stored in the database as timezone-aware UTC**
(`TIMESTAMP WITH TIME ZONE`) and loaded as aware `datetime` objects.

- `services/auth` — login, tokens, sessions
- `services/billing` — subscriptions and renewal jobs
- `services/notifications` — email/SMS
- `services/reports` — CSV exports
- `scripts/` — ops scripts run from cron
- `vendor/` — third-party code copied in, do not edit
