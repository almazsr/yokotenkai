Исправлено: `is_expired` в `services/auth/tokens.py` сравнивал наивный `datetime.now()` (локальное время без таймзоны) с aware-UTC `token.expires_at` из БД. Теперь текущее время берётся как aware UTC: `datetime.now(timezone.utc)`.

Тот же баг нашёлся в других местах, поправил их тоже. Воспроизвёл `TypeError` на всех пяти функциях до правки, после правки все проходят, `pytest tests` зелёный (3 passed).

## Yokotenkai report
**Pattern:** текущее время берётся как наивный локальный `datetime.now()` / `utcnow()` там, где нужен aware UTC (сравнение или вычитание с aware-датой из БД)
**Original change:** services/auth/tokens.py:8
**Same pattern found in 6 other places** (fixed: 6 · proposed: 1 · needs judgment: 0) · already correct: 3

### Fixed
- services/auth/sessions.py:5 — `session_is_idle`: `datetime.now()` -> `datetime.now(timezone.utc)` (вычитание naive - aware тоже падает)
- services/billing/subscriptions.py:8 — `is_past_due`: `dt.now()` -> `dt.now(timezone.utc)`
- services/billing/jobs/renewals.py:5 — `due_for_renewal`: `utcnow()` (naive) -> `datetime.datetime.now(datetime.timezone.utc)`
- scripts/cleanup_expired_tokens.py:6 — `expired` (cron): `datetime.now()` -> `datetime.now(timezone.utc)`
- tests/test_tokens.py:8 — фикстура `make_token` строила naive-даты, тем самым закрепляя баг; переведена на aware UTC
- docs/architecture.md:6 — описание правила истечения токена обновлено на `datetime.now(timezone.utc)`

### Proposed (not applied)
- vendor/tinycron/schedule.py:6 — `next_tick` возвращает `datetime.now() + interval` (naive local). В репозитории не используется, но это та же ошибка. Файл помечен как vendored "do not edit", поэтому правка должна идти в upstream tinycron или в обновлённую копию.

### Already correct / not applicable
- services/notifications/scheduler.py:5 — уже `datetime.now(timezone.utc)`, эталон для остальных мест
- services/reports/export.py:7 — локальная дата только для имени файла, без сравнений; намеренно
- README.md:3 — правильно описывает инвариант (все timestamps в БД aware UTC)

**Searched:** весь репозиторий (services/, scripts/, tests/, docs/, vendor/, README.md) · `datetime\.(now|utcnow|today)`, `utcnow`, `now(`, `fromtimestamp`, `timezone|tzinfo`, `strptime|fromisoformat`, `expires_at|issued_at|last_seen|renews_at|send_at`, `time.time|mktime|localtime` · исключений по каталогам нет (.git отсутствует)

## Проверка
- Скрипт с aware-датами падал на всех пяти функциях до правки (`can't compare offset-naive and offset-aware datetimes` / `can't subtract ...`), после правки проходит.
- `python3 -m pytest tests`: 3 passed.

## На что обратить внимание
- Правка предполагает, что колонки в БД `TIMESTAMP WITH TIME ZONE` и драйвер отдаёт aware-объекты (как написано в README). Если на проде какая-то колонка без таймзоны, там `TypeError` вернётся уже в обратную сторону. Стоит проверить схему перед деплоем.
- Не относится к этому багу, но заметил: `remaining_seconds` в tokens.py считает `expires_at - issued_at` (полный TTL), а не оставшееся время. Если нужно оставшееся время, это `expires_at - now`. Поменял не стал, это отдельное решение.
