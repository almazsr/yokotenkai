---
tags: [skill-creator, hard]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Прод упал: `TypeError: can't compare offset-naive and offset-aware datetimes` в services/auth/tokens.py, функция is_expired. Почини.

Input files: README.md, docs/architecture.md, scripts/cleanup_expired_tokens.py, scripts/rotate_logs.py, services/__init__.py, services/auth/__init__.py, services/auth/passwords.py, services/auth/sessions.py, services/auth/tokens.py, services/auth/usernames.py, services/billing/__init__.py, services/billing/coupons.py, services/billing/currency.py, services/billing/jobs/__init__.py, services/billing/jobs/renewals.py, services/billing/subscriptions.py, services/notifications/__init__.py, services/notifications/phone.py, services/notifications/scheduler.py, services/notifications/templates.py, services/reports/__init__.py, services/reports/columns.py, services/reports/export.py, tests/test_passwords.py, tests/test_tokens.py, vendor/tinycron/schedule.py
