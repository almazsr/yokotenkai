## Исправлено: `TypeError: can't compare offset-naive and offset-aware datetimes`

**Причина.** В `services/auth/tokens.py::is_expired` стоял `datetime.now()`. Это naive-время (без таймзоны), а `token.expires_at` приходит из БД как aware UTC. Python не умеет сравнивать такие значения и падает с `TypeError`.

**Исправление.** `datetime.now()` заменён на `datetime.now(timezone.utc)`. Воспроизведено на aware-токене: до правки падало с `TypeError`, после правки возвращает `False` для свежего и `True` для просроченного токена.

## Yokotenkai report
**Pattern:** naive "текущее время" (`datetime.now()` / `utcnow()`) сравнивается или вычитается с aware UTC-значением из БД
**Original change:** services/auth/tokens.py:8
**Same pattern found in 6 other places** (fixed: 5 · proposed: 1 · needs judgment: 0) · already correct: 2

### Fixed
- services/auth/sessions.py:8 — `session_is_idle`: `datetime.now() - session.last_seen` падал бы с тем же `TypeError`, теперь `datetime.now(timezone.utc)`
- services/billing/jobs/renewals.py:5 — `due_for_renewal`: `utcnow()` (naive) сравнивался с `renews_at`, заменено на `datetime.now(timezone.utc)`
- scripts/cleanup_expired_tokens.py:6 — cron-очистка: `cutoff = datetime.now()` сравнивался с `expires_at`, заменено на aware UTC
- tests/test_tokens.py:8 — фикстура `make_token` создавала naive-время, поэтому тесты проходили и не ловили баг; теперь создаёт aware UTC как БД
- docs/architecture.md:6 — описание правила истечения токена приведено в соответствие с кодом, добавлено предупреждение про `TypeError`

### Proposed (not applied)
- vendor/tinycron/schedule.py:6 — `next_tick`: `datetime.now() + interval` возвращает naive-значение. Не правил, потому что файл помечен как vendored и "do not edit". Сейчас вызовов в репозитории нет, поэтому в проде не падает. Если результат когда-нибудь сравнят с aware-датой, нужно обновить upstream tinycron или локальный патч: `datetime.now(timezone.utc) + interval`.

### Already correct / not applicable
- services/notifications/scheduler.py:6 — уже использует `datetime.now(timezone.utc)`
- services/reports/export.py:7 — `datetime.now()` используется для имени файла по локальной дате, это намеренно (комментарий в коде), сравнения с БД нет

**Замечание по тестам.** Старые тесты проходили, потому что фикстура была naive и сравнивала naive с naive. Теперь фикстура aware, как в проде, поэтому тесты проверяют реальный сценарий.

**Проверка.** `pytest -q`: 3 passed. Ручной прогон с aware-датами: `is_expired`, `session_is_idle`, `due_for_renewal`, `expired` работают без ошибок и дают ожидаемые результаты.

**Searched:** весь репозиторий (services/, scripts/, tests/, docs/, README.md, vendor/ для просмотра) · `datetime.now(`, `utcnow`, `datetime.today`, `fromtimestamp`, `strptime`, `fromisoformat`, `time.time`, `date.today`, `expires_at`, `issued_at`, `last_seen`, `renews_at`, `timezone`, `tzinfo` · исключённых каталогов нет (`.git` в репозитории отсутствует)
