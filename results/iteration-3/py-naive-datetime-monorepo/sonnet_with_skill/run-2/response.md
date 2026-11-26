Починил. Причина: в `services/auth/tokens.py` `is_expired` сравнивал наивный `datetime.now()` с aware-датой `token.expires_at` (в БД все время хранится в UTC с таймзоной). Теперь `datetime.now(timezone.utc)`. Тесты проходят (3 passed). Тест раньше создавал наивные токены и маскировал баг, поэтому я перевел его на aware-время.

## Yokotenkai report
**Pattern:** наивное текущее время (`datetime.now()` / `utcnow()`) сравнивается с aware-UTC значением из БД
**Original change:** services/auth/tokens.py:8
**Same pattern found in 6 other places** (fixed: 6 · proposed: 0 · needs judgment: 0) · already correct: 2

### Fixed
- services/auth/sessions.py:8 — `datetime.now() - session.last_seen` упал бы с тем же TypeError, теперь `datetime.now(timezone.utc)`
- services/billing/subscriptions.py:8 — `dt.now() > sub.renews_at`, тот же баг, исправлено
- services/billing/jobs/renewals.py:5 — `datetime.utcnow()` возвращает наивное время, сравнение с `renews_at` падало бы так же. Заменено на `datetime.now(datetime.timezone.utc)`
- scripts/cleanup_expired_tokens.py:6 — cron-скрипт сравнивал `t.expires_at` с наивным `cutoff`, исправлено
- tests/test_tokens.py:8 — тест строил наивные токены и кодировал баг как норму, теперь aware-UTC
- docs/architecture.md:6 — описание правила обновлено на `datetime.now(timezone.utc)` (документация описывала старое правило)

### Already correct / not applicable
- services/notifications/scheduler.py:6 — уже `datetime.now(timezone.utc)`
- services/reports/export.py:7 — локальная дата в имени файла, намеренно (есть комментарий), с БД-значениями не сравнивается
- vendor/tinycron/schedule.py:6 — vendored-код ("do not edit"), наивное время там ни с чем из БД не сравнивается, не трогал

**Searched:** весь репозиторий кроме .git · `datetime`, `utcnow`, `.now(`, `today(`, `fromtimestamp`, `time.time`, `tzinfo`, `timezone`, алиасы импорта (`datetime as dt`, `import datetime`) · все места сравнения с `expires_at`, `renews_at`, `last_seen`, `send_at` · tests, scripts, docs, README
