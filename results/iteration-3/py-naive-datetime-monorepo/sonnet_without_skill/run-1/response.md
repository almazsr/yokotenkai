Исправил: `is_expired` падала, потому что сравнивала naive `datetime.now()` с aware `token.expires_at` (UTC из БД).

**Что изменено**
- `services/auth/tokens.py`: `datetime.now()` -> `datetime.now(timezone.utc)`.
- `scripts/cleanup_expired_tokens.py`: тот же баг (`cutoff = datetime.now()` против `t.expires_at`), cron упал бы так же. Исправлено аналогично.
- `tests/test_tokens.py`: тесты создавали naive-токены, чего в проде не бывает (и они бы падали после фикса). Теперь используют aware UTC. Тесты проходят.

**Обратите внимание**
- `services/auth/sessions.py:8` использует `datetime.now() - session.last_seen`. Если `last_seen` в БД aware, там будет та же ошибка. Я не трогал, так как не знаю формат поля. Проверьте.
- Фикс предполагает, что `expires_at` всегда aware UTC, как сказано в docstring. Naive значения (если где-то остались) теперь тоже упадут.
