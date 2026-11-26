`config/settings.py` в порядке, `app/cache.py` менять не пришлось: он уже читает `settings.CACHE_REDIS_URL`, и имя совпадает с тем, что ты поставил в `settings.py`. Тесты не запускал, их в репозитории нет.

Старое имя `REDIS_URL` при этом осталось в окружении и конфигах. Без правок веб-приложение упало бы на старте с `KeyError: 'CACHE_REDIS_URL'`, потому что в `settings.py` у этой переменной нет значения по умолчанию. Я поправил эти места.

## Yokotenkai report
**Pattern:** env-переменная `REDIS_URL` (кэш) переименована в `CACHE_REDIS_URL`, а старое имя осталось в окружении, конфигах, скриптах и документации.
**Original change:** `config/settings.py:4`
**Same pattern found in 7 other places** (fixed: 6 · proposed: 0 · needs judgment: 1) · already correct: 4

### Fixed
- `deploy/k8s/web-deployment.yaml:14` — `name: REDIS_URL` заменён на `CACHE_REDIS_URL`. Ключ секрета `redis-url` не менял.
- `.github/workflows/ci.yml:9` — в `env` теперь `CACHE_REDIS_URL`.
- `docker-compose.yml:6` — сервису `web` теперь передаётся `CACHE_REDIS_URL`.
- `scripts/healthcheck.sh:3` — `redis-cli -u "$CACHE_REDIS_URL"`.
- `.env.example:2` — добавлен `CACHE_REDIS_URL`. `REDIS_URL` оставлен для worker (см. ниже).
- `README.md:8` — в таблице переменных указан `CACHE_REDIS_URL`, с пометкой, что worker пока читает `REDIS_URL`.
- Дополнительно: в `CHANGELOG.md` добавлена запись в раздел Unreleased. Старые записи (1.4.0) не трогал, это история. В счёт N эту запись не включаю.

### Needs judgment
- `worker/src/config.ts:2` — worker читает `process.env.REDIS_URL` для очереди, а `docker-compose` отдаёт ему `.env` через `env_file`. Я не переименовывал переменную там. Иначе worker молча упал бы на дефолт `redis://localhost:6379/0`, который в контейнере не работает. Поэтому в `.env.example` пока лежат обе переменные.
  - Рекомендация: если очередь worker должна жить в том же Redis, что и кэш, перевести `config.ts` на `CACHE_REDIS_URL` и убрать `REDIS_URL` из `.env.example`.
  - Если очередь должна быть отдельной, лучше дать ей своё имя, например `QUEUE_REDIS_URL`. Скажи, какой вариант нужен.

### Already correct / not applicable
- `app/cache.py:5` уже использует `settings.CACHE_REDIS_URL`.
- `app/sessions.py:5` использует `SESSION_REDIS_URL`, это другая переменная.
- Строки с `SESSION_REDIS_URL` в `ci.yml`, `docker-compose.yml`, k8s, `.env.example` и `README.md` относятся к другой переменной.
- `CHANGELOG.md` 1.4.0 — историческая запись, оставлена как есть.

**Searched:** весь репозиторий, кроме `.git`. Запросы: `REDIS_URL`, `os.environ`, `getenv`, `process.env`, `redis`. Просмотрены Python, TS, YAML, shell, `.env.example`, README и CHANGELOG. Другие потребители `settings.CACHE_REDIS_URL` в `app/` не найдены.

**Что нужно от тебя:** при деплое нужно задать `CACHE_REDIS_URL` в реальном окружении. В k8s секрет `web` не менялся, только имя переменной, так что значение подтянется из него.
