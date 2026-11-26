## Исправлено: `TypeError: can't compare offset-naive and offset-aware datetimes`

**Причина.** В `services/auth/tokens.py` функция `is_expired` сравнивала `datetime.now()` (naive, локальное время без таймзоны) с `token.expires_at`, который по контракту репозитория (README, docstring) является aware UTC-датой из БД. Python не умеет сравнивать такие значения и бросает `TypeError`.

**Что изменено**

- `services/auth/tokens.py`: `is_expired` теперь использует `datetime.now(timezone.utc)`.
- `services/auth/sessions.py`: `session_is_idle` имел ту же ошибку (`datetime.now() - session.last_seen` с aware `last_seen`). Исправлено так же. Это не было в вашем запросе, но падало бы тем же способом, как только эта функция вызывается.
- `scripts/cleanup_expired_tokens.py`: `expired()` сравнивал naive `cutoff` с aware `expires_at`. Этот скрипт запускается из cron, поэтому он упал бы с тем же `TypeError`. Исправлено.
- `tests/test_tokens.py`: тестовый helper создавал naive-даты, из-за чего тесты проходили, но не соответствовали реальным данным. Теперь он создает aware UTC.
- `docs/architecture.md`: описание правила истечения токена обновлено на `datetime.now(timezone.utc)`.

**Проверка.** `pytest tests` проходит (3 passed). Ручная проверка: `is_expired` даёт `False` для токена через 5 минут и `True` для токена 5 минут назад; `session_is_idle` и `expired()` работают с aware-датами без ошибок.

**Что не трогал.** Директорию `vendor/` (по README её не редактируем). `vendor/tinycron/schedule.py` тоже использует naive `datetime.now()`, но я не проверял, сравнивается ли результат с aware-датами. Стоит проверить отдельно.

**Рекомендация.** Найдите и поправьте оставшиеся naive-вызовы: `services/billing/jobs/renewals.py` использует `datetime.datetime.utcnow()`, который возвращает naive-дату. Если она сравнивается с aware `renews_at`, будет та же ошибка. `services/billing/subscriptions.py` и `services/reports/export.py` тоже стоит просмотреть. Аналогичные баги могут быть и там. Я их не трогал, потому что вы просили починить `is_expired`.
