Исправлено. Причина: в `is_expired` стояло `datetime.now()` (naive, локальное время), а `token.expires_at` приходит из БД как aware UTC (см. README). Сравнение naive с aware даёт `TypeError`. Теперь `datetime.now(timezone.utc)` (`services/auth/tokens.py:8`).

Тест `tests/test_tokens.py` создавал naive-токены, то есть кодировал баг. Я перевёл его на aware UTC. Тесты проходят (3 passed).

## Yokotenkai report
**Pattern:** naive `datetime.now()` / `utcnow()` сравнивается или вычитается с aware-UTC значениями из БД
**Original change:** services/auth/tokens.py:8
**Same pattern found in 6 other places** (fixed: 6 · proposed: 0 · needs judgment: 0) · already correct: 2

### Fixed
- services/auth/sessions.py:8 — `datetime.now() - session.last_seen` падал бы так же, теперь `now(timezone.utc)`
- services/billing/subscriptions.py:8 — `dt.now() > sub.renews_at`, исправлено так же
- services/billing/jobs/renewals.py:5 — `utcnow()` возвращает naive, `s.renews_at <= now` падал бы, теперь `datetime.now(datetime.timezone.utc)`
- scripts/cleanup_expired_tokens.py:6 — cron-скрипт сравнивал naive `cutoff` с `t.expires_at`, исправлено
- docs/architecture.md:6 — в документации была формула `datetime.now() >= ...`, обновлена
- tests/test_tokens.py:8 — фикстура создавала naive-токены, переведена на `now(timezone.utc)`

### Already correct / not applicable
- services/notifications/scheduler.py:6 — уже `now(timezone.utc)`.
- services/reports/export.py:7 — naive `now()` нужен намеренно (локальная дата в имени файла, с БД не сравнивается).
- vendor/tinycron/schedule.py:6 — naive `now()`, но это vendored-код ("do not edit"), и с данными из БД он не сравнивается. Не трогал.

**Searched:** весь репозиторий · `datetime|utcnow|\.now\(|today\(|fromtimestamp|time\.time|timezone|tzinfo`, все сравнения с `expires_at`/`renews_at`/`last_seen`/`send_at`, доки и тесты · исключено: `.git`
