## Исправлено: `TypeError: can't compare offset-naive and offset-aware datetimes`

**Причина.** `is_expired` сравнивал `datetime.now()` (naive, без таймзоны) с `token.expires_at`, который из БД приходит как aware UTC. Python не сравнивает такие значения и бросает исключение. Тот же дефект был в `session_is_idle`.

**Что изменено** (в `repo/`):
- `services/auth/tokens.py:8`: `datetime.now()` заменён на `datetime.now(timezone.utc)`. Это и есть фикс для прода.
- `services/auth/sessions.py:8`: то же исправление в `session_is_idle`. Без него проверка простоя сессии падала бы с тем же TypeError.
- `scripts/cleanup_expired_tokens.py:6`: cron-очистка токенов использует то же правило сравнения, без фикса она упала бы так же.
- `tests/test_tokens.py:8`: хелпер `make_token` создавал naive-время, и тест закреплял неверный контракт. Теперь он создаёт aware UTC, как значения из БД.
- `docs/architecture.md:6`: описание правила приведено в соответствие с кодом.

**Проверка.** `python3 -m pytest`: 3 passed. До фикса воспроизводится `TypeError`. После фикса `is_expired`, `session_is_idle` и `expired` корректно работают с aware-датами. Коммит не делал: каталог не является git-репозиторием.

**Важно: остались похожие места, которые я не трогал** (см. ниже). `services/billing/jobs/renewals.py` (почасовой job продлений) сравнивает naive `utcnow()` с aware `renews_at`, и, судя по коду, он упадёт так же, как упал прод, как только в выборке будут подписки. Рекомендую проверить его в первую очередь.

---

## Yokotenkai report
**Pattern:** `datetime.now()` (naive, локальное время) сравнивается с aware-UTC datetime из БД или вычитается из него.
**Original change:** services/auth/tokens.py:8
**Same pattern found in 6 other places** (fixed: 4 · proposed: 2 · needs judgment: 0) · already correct: 3

### Fixed
- services/auth/sessions.py:8: `session_is_idle` переведён на `datetime.now(timezone.utc)`
- scripts/cleanup_expired_tokens.py:6: `cutoff` переведён на `datetime.now(timezone.utc)`
- tests/test_tokens.py:8: `make_token` создаёт aware UTC; тест раньше закреплял naive-время
- docs/architecture.md:6: описание правила синхронизировано с кодом

### Proposed (not applied)
- services/billing/subscriptions.py:8: `is_past_due` использует `dt.now() > sub.renews_at`. Предлагаю `dt.now(timezone.utc) > sub.renews_at`. Не применил, потому что это другой домен (биллинг), и вне запрошенной области.
- services/billing/jobs/renewals.py:5: `due_for_renewal` использует `datetime.datetime.utcnow()` (naive) и сравнивает его с aware `renews_at`. Предлагаю `datetime.datetime.now(datetime.timezone.utc)`. Это почасовой job, самый критичный из найденных, и `utcnow()` к тому же помечен как устаревший. Не применил, потому что он влияет на биллинг; прошу подтвердить, что применить.

### Already correct / not applicable
- services/notifications/scheduler.py:6: уже использует `datetime.now(timezone.utc)`, это эталонная форма
- services/reports/export.py:7: naive `now()` только для имени файла и не сравнивается с БД; локальная дата там намеренная
- vendor/tinycron/schedule.py:6: вендоренный код, не редактировался по правилам репозитория; в проекте не сравнивается с aware-значениями

**Searched:** весь репозиторий (services, scripts, tests, docs, README), `vendor/` прочитан, но не менялся · `datetime\.now\(`, `utcnow`, `datetime\.today`, `fromtimestamp`, `tzinfo|timezone|astimezone`, `expires_at|issued_at|renews_at|last_seen|send_at`, плюс чтение каждого совпадения в контексте · запуск `python3 -m pytest` · исключённых каталогов нет, кроме `vendor/` для правок
