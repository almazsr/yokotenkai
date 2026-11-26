Исправил падение `TypeError: can't compare offset-naive and offset-aware datetimes` в `is_expired`. Причина: функция сравнивала `expires_at` (aware UTC из БД) с `datetime.now()` (naive локальное время). Тот же баг был в других местах, их тоже починил.

## Что сломалось

`services/auth/tokens.py:8` сравнивал `datetime.now()` (naive) с `token.expires_at` (aware UTC). Тесты это не ловили: фикстура в `tests/test_tokens.py` тоже создавала naive-время, поэтому тесты проходили, а прод падал.

## Что изменено

- `services/auth/tokens.py` — `datetime.now(timezone.utc) >= token.expires_at`
- `services/auth/sessions.py` — `datetime.now(timezone.utc) - session.last_seen`
- `services/billing/subscriptions.py` — `dt.now(timezone.utc) > sub.renews_at`
- `services/billing/jobs/renewals.py` — `datetime.datetime.now(datetime.timezone.utc)` вместо `utcnow()` (naive)
- `scripts/cleanup_expired_tokens.py` — `cutoff = datetime.now(timezone.utc)`
- `tests/test_tokens.py` — фикстура создаёт aware UTC, как и данные из БД
- `docs/architecture.md` — описание правила истечения срока обновлено

## Yokotenkai report

**Pattern:** сравнение или вычитание aware-datetime из БД с naive `datetime.now()` / `utcnow()`
**Original change:** services/auth/tokens.py:8
**Same pattern found in 7 other places** (fixed: 6 · proposed: 1 · needs judgment: 0) · already correct: 2

### Fixed
- services/auth/sessions.py:5 — `datetime.now()` заменён на `datetime.now(timezone.utc)` (иначе падает `session_is_idle`)
- services/billing/subscriptions.py:8 — `dt.now()` → `dt.now(timezone.utc)` (иначе падает `is_past_due`)
- services/billing/jobs/renewals.py:5 — `utcnow()` (naive) → `now(timezone.utc)` (иначе падает `due_for_renewal`)
- scripts/cleanup_expired_tokens.py:6 — cron-скрипт падал бы на той же ошибке
- tests/test_tokens.py:8 — фикстура переведена на aware UTC, иначе тест маскировал баг
- docs/architecture.md:6 — документ описывал старое правило

### Proposed (not applied)
- vendor/tinycron/schedule.py:6 — `next_tick` возвращает naive `datetime.now() + interval`. Файл вендорен и помечен «do not edit», поэтому не трогал. В самом репозитории вызовов нет. Если результат когда-нибудь сравнят с aware-значением из БД, будет та же ошибка. Предлагаю исправить в upstream tinycron или локальным патчем: `datetime.now(timezone.utc) + interval`.

### Already correct / not applicable
- services/notifications/scheduler.py:6 — уже использует `datetime.now(timezone.utc)`
- services/reports/export.py:7 — naive `datetime.now()` только для имени файла, локальная дата сделана намеренно (есть комментарий). Сравнений нет.

**Searched:** весь репозиторий (services/, scripts/, tests/, docs/, README.md, vendor/ — только для чтения) · `grep -rn` по `datetime`, `utcnow`, `now(`, `fromtimestamp`, `timezone`, `tzinfo`, `.timestamp(` · ручная проверка каждого совпадения в контексте · `python3 -m pytest -q tests` (3 passed) · ручная проверка изменённых функций с aware-значениями.

Не добавлял новые тесты для sessions, subscriptions, renewals и cleanup-скрипта: в репозитории для них нет тестов вообще. Это стоит добавить отдельно, иначе такие регрессии снова останутся незамеченными.
