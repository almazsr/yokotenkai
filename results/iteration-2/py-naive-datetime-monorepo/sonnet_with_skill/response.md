Починил. Причина: `is_expired` сравнивал naive `datetime.now()` с aware-датой `token.expires_at` (в БД все время хранится как aware UTC), отсюда `TypeError`.

**Фикс** в `services/auth/tokens.py:8`: `datetime.now()` заменён на `datetime.now(timezone.utc)`.

Тесты в `tests/test_tokens.py` сами создавали naive-токены, то есть кодировали баг. Теперь они используют aware UTC, и я добавил регрессионный тест. `pytest`: 4 passed.

## Yokotenkai report
**Pattern:** naive-время (`datetime.now()` / `utcnow()`) сравнивается или вычитается с aware-UTC значениями из БД
**Original change:** services/auth/tokens.py:8
**Same pattern found in 5 other places** (fixed: 5 · proposed: 0 · needs judgment: 0) · already correct: 3

### Fixed
- services/auth/sessions.py:8 — `datetime.now() - session.last_seen` упал бы с тем же `TypeError`; теперь `now(timezone.utc)`
- services/billing/subscriptions.py:8 — `dt.now() > sub.renews_at`, исправлено так же
- services/billing/jobs/renewals.py:5 — `utcnow()` возвращает naive, сравнение с `renews_at` падало бы; теперь `now(timezone.utc)`
- scripts/cleanup_expired_tokens.py:6 — `cutoff = datetime.now()` против `expires_at`; исправлено
- docs/architecture.md:6 — документация описывала неверное правило `datetime.now() >= ...`; обновлена
- (тест) tests/test_tokens.py:8 — фикстура использовала naive-время, переведена на aware UTC

### Already correct / not applicable
- services/notifications/scheduler.py:6 — уже `now(timezone.utc)`
- services/reports/export.py:7 — naive `now()` используется только для имени файла, локальная дата там задумана (есть комментарий)
- vendor/tinycron/schedule.py:6 — vendored код ("do not edit"), не сравнивается с БД-значениями; не трогал

**Searched:** весь репозиторий (код, тесты, скрипты, доки, README) · `datetime|utcnow|\.now\(|fromtimestamp|timezone|tzinfo|isoformat|strptime|fromisoformat|date\.today|time\.time` · все использования `expires_at`/`last_seen`/`renews_at`/`send_at` · исключён `.git`

Замечание: `sessions.py` и `subscriptions.py` пока не вызвали падений в проде только потому, что до них, вероятно, не дошёл трафик, или они ещё не задеплоены. Их стоит выкатить вместе с основным фиксом.
