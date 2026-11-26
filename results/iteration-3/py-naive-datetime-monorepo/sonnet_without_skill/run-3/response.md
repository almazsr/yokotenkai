**Починил.** Причина: в `is_expired` (`services/auth/tokens.py`) сравнивался наивный `datetime.now()` с aware-датой `token.expires_at` (UTC из БД). Теперь используется `datetime.now(timezone.utc)`.

Изменения:
- `services/auth/tokens.py`: `datetime.now()` заменён на `datetime.now(timezone.utc)`.
- `tests/test_tokens.py`: фикстура создавала наивные даты, то есть повторяла баг и скрывала его. Теперь токены в тестах aware (UTC). Тесты проходят.

**Не трогал, но там тот же баг** (наивный `now()` против aware-значений из БД). Эти места упадут с той же ошибкой:
- `services/auth/sessions.py`, `session_is_idle`: `datetime.now() - session.last_seen`.
- `scripts/cleanup_expired_tokens.py`, `expired`: `datetime.now()` сравнивается с `t.expires_at`.

Если хотите, поправлю и их.
