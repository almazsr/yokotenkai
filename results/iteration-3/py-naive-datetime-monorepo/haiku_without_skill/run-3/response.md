## Исправлено: `TypeError: can't compare offset-naive and offset-aware datetimes`

**Причина.** В `services/auth/tokens.py` функция `is_expired` сравнивала `datetime.now()` (naive, локальное время) с `token.expires_at`, который по README и `docs/architecture.md` приходит из БД как aware UTC. Python не умеет сравнивать такие значения, поэтому падало исключение.

**Что сделано:**

- `services/auth/tokens.py`: `is_expired` теперь использует `datetime.now(timezone.utc)`.
- Тот же дефект был в двух других местах, и он упал бы так же:
  - `services/auth/sessions.py`: `session_is_idle` (`last_seen` тоже aware UTC).
  - `scripts/cleanup_expired_tokens.py`: `expired` (cron-скрипт очистки токенов).
  Исправлены аналогично.
- `tests/test_tokens.py`: фикстура `make_token` переведена на aware UTC. Со старым naive-значением тесты после фикса падали бы.
- `docs/architecture.md`: описано правило сравнения с `datetime.now(timezone.utc)`.

**Проверка.** Воспроизвел ошибку на исходном коде. После правки `pytest` проходит (3 passed), а `is_expired`, `session_is_idle`, `expired` и `remaining_seconds` работают на aware-датах.

**Что стоит проверить на проде:**

- Если где-то в проде значения `expires_at` или `last_seen` сохранялись как naive, эта правка их не исправит. По README все значения должны быть aware UTC, поэтому такого быть не должно, но стоит убедиться по схеме БД (`TIMESTAMP WITH TIME ZONE`).
- `services/billing/jobs/renewals.py` использует `datetime.datetime.utcnow()` (naive). Сейчас это не падает, потому что `renews_at` тоже naive, но если поле когда-нибудь станет aware, будет та же ошибка. Я его не трогал, так как это вне запроса.
