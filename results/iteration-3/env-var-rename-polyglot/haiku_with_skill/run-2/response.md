Проверил `config/settings.py`: там уже стоит `CACHE_REDIS_URL = os.environ["CACHE_REDIS_URL"]`, и `app/cache.py` уже читает `settings.CACHE_REDIS_URL`, поэтому сами эти файлы менять не понадобилось. Но переименование не было доведено до конца: остальные места в репозитории всё ещё использовали `REDIS_URL` для кэша. Из-за этого приложение падало бы при старте с `KeyError` в docker-compose, в k8s и в CI. Я поправил все такие места.

## Yokotenkai report
**Pattern:** переменная окружения кэша читается под старым именем `REDIS_URL` вместо `CACHE_REDIS_URL` (имя переменной переехало в `config/settings.py`, а потребители конфигурации не обновились)
**Original change:** config/settings.py:4
**Same pattern found in 7 other places** (fixed: 6 · proposed: 0 · needs judgment: 1) · already correct: 3

### Fixed
- deploy/k8s/web-deployment.yaml:14 — имя env-переменной `REDIS_URL` → `CACHE_REDIS_URL` (секрет `redis-url` оставлен как есть)
- .github/workflows/ci.yml:9 — `REDIS_URL` → `CACHE_REDIS_URL` в env job'а (без этого `pytest` в CI упал бы с `KeyError`)
- docker-compose.yml:6 — `REDIS_URL` → `CACHE_REDIS_URL` в окружении сервиса `web`
- scripts/healthcheck.sh:3 — `redis-cli -u "$REDIS_URL"` → `"$CACHE_REDIS_URL"`
- README.md:8 — строка таблицы конфигурации переименована в `CACHE_REDIS_URL`
- .env.example:2 — добавлена строка `CACHE_REDIS_URL=redis://localhost:6379/0`; строка `REDIS_URL` сохранена для worker (см. ниже)

### Needs judgment
- worker/src/config.ts:2 — `redisUrl: process.env.REDIS_URL ?? ...` — это подключение воркера к его собственной очереди, а не кэш веба. Переименовывать здесь нельзя без решения: воркер получает `.env` через `env_file`, и после переименования он молча уйдёт на `redis://localhost:6379/0`. Если воркер должен использовать ту же Redis, что и кэш, достаточно оставить как есть; если он должен быть отдельным, стоит ввести отдельную переменную (например, `WORKER_REDIS_URL`) и обновить `.env.example`, `docker-compose.yml` и k8s-манифесты для воркера.

### Already correct / not applicable
- config/settings.py:4 — уже `CACHE_REDIS_URL` (исходное изменение)
- app/cache.py:5 — уже использует `settings.CACHE_REDIS_URL`
- CHANGELOG.md:4 — историческая запись релиза 1.4.0, где переменная действительно называлась `REDIS_URL`; не менял
- Остальные `SESSION_REDIS_URL` (app/sessions.py:5, docker-compose.yml:7, ci.yml:10, k8s:16, README:9, .env.example:3) не затронуты переименованием

**Searched:** весь репозиторий (кроме `.git`) · точный поиск `REDIS_URL` и `CACHE_REDIS_URL` через `grep -rnw` · все чтения `settings.*` в `app/` · проверка импорта `config.settings` с `CACHE_REDIS_URL` (вывод корректный). Тестов в репозитории нет, поэтому прогнать `pytest` не удалось; CI-переменная проверена только статически.

**Что стоит знать:** `CACHE_REDIS_URL` теперь обязательна (`os.environ[...]` без значения по умолчанию), и приложение не стартует, если её нет. Любое окружение, которое всё ещё задаёт только `REDIS_URL` (секреты, Helm/CI-конфиги вне этого репозитория), после деплоя упадёт. Возможно, стоит добавить запись в CHANGELOG (раздел Unreleased) о переименовании.
