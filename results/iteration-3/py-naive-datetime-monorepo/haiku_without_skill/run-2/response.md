## Исправлено: `TypeError: can't compare offset-naive and offset-aware datetimes`

**Причина.** В `services/auth/tokens.py` функция `is_expired` сравнивала `datetime.now()` (naive, локальное время) с `token.expires_at`, который по контракту и из БД приходит как aware UTC. Python не умеет сравнивать такие значения и падает с `TypeError`.

**Что изменено** (репозиторий `outputs/repo`):

- `services/auth/tokens.py`: `is_expired` использует `datetime.now(timezone.utc)`. Это основной фикс.
- Те же ошибка была в других местах, где naive `now()`/`utcnow()` сравнивался с aware-значениями из БД. Они упали бы так же, поэтому исправлены тем же способом:
  - `services/auth/sessions.py`: `session_is_idle` (`datetime.now(timezone.utc) - session.last_seen`).
  - `services/billing/subscriptions.py`: `is_past_due` (`dt.now(timezone.utc) > sub.renews_at`).
  - `services/billing/jobs/renewals.py`: `due_for_renewal` вместо `utcnow()` (`datetime.datetime.now(datetime.timezone.utc)`).
  - `scripts/cleanup_expired_tokens.py`: `expired` (cron-скрипт, тот же `TypeError`).
- `tests/test_tokens.py`: `make_token` теперь создаёт aware UTC-время. Старые тесты использовали naive `datetime.now()`, поэтому проходили на сломанном коде и не поймали баг.
- `docs/architecture.md`: описание правила истечения токена и сессии приведено в соответствие с кодом.

**Проверка.** `pytest`: 3 passed. Все модули проходят `py_compile`. Прод и деплой я не трогал, коммит не делал.

**Не тронуто намеренно:**
- `services/reports/export.py` использует naive `datetime.now()` только для имени файла, сравнения там нет.
- `vendor/tinycron/schedule.py` лежит в `vendor/` и по правилам README не редактируется.

**Что стоит проверить перед выкладкой:** убедиться, что все значения `expires_at`, `last_seen`, `renews_at` и `send_at` действительно приходят из БД как aware (`TIMESTAMP WITH TIME ZONE`, как написано в README). Если где-то есть naive-значения, сравнение с aware-`now` упадёт уже в другом месте.
