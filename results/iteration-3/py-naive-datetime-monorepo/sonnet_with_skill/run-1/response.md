Исправил. `is_expired` падал, потому что сравнивал naive `datetime.now()` с aware `token.expires_at` (в БД все время хранится в aware UTC, это написано в README).

**Фикс:** `services/auth/tokens.py:8` теперь использует `datetime.now(timezone.utc)`. Тесты в `tests/test_tokens.py` создавали токены с naive временем, то есть закрепляли баг. Я перевел их на aware UTC и добавил регрессионный тест. `pytest`: 4 passed.

## Yokotenkai report
**Pattern:** naive `datetime.now()` / `utcnow()` сравнивается с aware UTC-значениями из БД.
**Original change:** services/auth/tokens.py:8
**Same pattern found in 6 other places** (fixed: 5 · proposed: 1 · needs judgment: 0) · already correct: 2

### Fixed
- services/auth/sessions.py:8 — `datetime.now() - session.last_seen` упал бы с тем же TypeError, теперь `now(timezone.utc)`
- services/billing/subscriptions.py:8 — `dt.now() > sub.renews_at`, исправлено так же
- services/billing/jobs/renewals.py:5 — `utcnow()` возвращает naive время, а `renews_at` aware, поэтому тоже падало. Теперь `datetime.datetime.now(datetime.timezone.utc)`
- scripts/cleanup_expired_tokens.py:6 — `cutoff = datetime.now()` сравнивался с `t.expires_at`, исправлено
- docs/architecture.md:6 — в описании правила истечения токена был `datetime.now()`, обновил

### Proposed (not applied)
- vendor/tinycron/schedule.py:6 — `datetime.now() + interval` возвращает naive время. Файл вендорный ("do not edit"), и в нашем коде значение пока не сравнивается с aware. Если `next_tick` где-то сравнивают с данными из БД, нужен либо патч вендора, либо обертка на нашей стороне.

### Already correct / not applicable
- services/notifications/scheduler.py:6 — уже использует `now(timezone.utc)`
- services/reports/export.py:7 — naive `now()` нужен намеренно (имя файла по локальной дате, комментарий в коде), сравнения нет

**Searched:** весь репозиторий (код, тесты, скрипты, vendor, доки) · `datetime`, `utcnow`, `.now(`, `today(`, `fromtimestamp`, `time.time`, `tzinfo`, `timezone`, импорты под алиасами (`dt`, `import datetime`) · исключений нет, `.git` пропущен

Замечание: `services/auth/sessions.py` и `services/billing/*` сейчас тоже были бы источником падений в проде, так что их стоит выкатить вместе с основным фиксом.
