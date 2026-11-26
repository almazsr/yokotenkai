**Исправлено** `is_expired` в `services/auth/tokens.py`.

**Причина:** `expires_at` приходит из БД как aware-datetime (UTC), а функция сравнивала его с `datetime.now()`, то есть с naive-временем. Python не сравнивает такие значения и бросает `TypeError`.

**Фикс:** `datetime.now()` заменён на `datetime.now(timezone.utc)`. Заодно поправил `tests/test_tokens.py`: там токены тоже делались через naive `datetime.now()`, то есть тесты не воспроизводили прод-данные. Теперь они используют aware-время. `pytest tests/test_tokens.py` проходит.

**Тот же баг есть в двух других местах, я их не трогал**, потому что вы просили только `is_expired`:
- `services/auth/sessions.py`, `session_is_idle`: `datetime.now() - session.last_seen`. `last_seen` там aware UTC, так что будет такой же `TypeError`.
- `scripts/cleanup_expired_tokens.py`, `expired`: `datetime.now()` сравнивается с `t.expires_at`.

Исправляются так же, через `datetime.now(timezone.utc)`. Починить?

Ещё `remaining_seconds` считает разницу `expires_at - issued_at`. Это безопасно, только если `issued_at` тоже aware. Я не проверял.
