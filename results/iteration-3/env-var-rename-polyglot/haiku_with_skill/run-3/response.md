Проверил `config/settings.py` и `app/cache.py`.

- `config/settings.py` уже в порядке: `CACHE_REDIS_URL = os.environ["CACHE_REDIS_URL"]`.
- `app/cache.py` уже читает `settings.CACHE_REDIS_URL`, менять его не понадобилось.

Но старое имя `REDIS_URL` осталось в других местах, и без правок веб-приложение бы не стартовало (KeyError) и CI упал бы на тестах. Я поправил их по тому же шаблону.

## Yokotenkai report
**Pattern:** кеш-Redis берётся из переменной `REDIS_URL` вместо `CACHE_REDIS_URL` (переменная для кеша переименована, а старое имя в конфигах и документации осталось).
**Original change:** config/settings.py:4
**Same pattern found in 7 other places** (fixed: 6 · proposed: 1 · needs judgment: 0) · already correct: 2

### Fixed
- `.env.example:2` — строка кеша переименована в `CACHE_REDIS_URL`
- `.env.example:4` — `REDIS_URL` оставлен с комментарием, потому что воркер читает его через `env_file` (см. ниже)
- `.github/workflows/ci.yml:9` — `REDIS_URL` → `CACHE_REDIS_URL`, иначе pytest падает с KeyError
- `docker-compose.yml:6` — переменная веб-сервиса переименована
- `deploy/k8s/web-deployment.yaml:14` — имя env переименовано; ключ секрета `redis-url` сохранён, чтобы не менять существующий Secret
- `README.md:8` — таблица конфигурации обновлена
- `scripts/healthcheck.sh:3` — `redis-cli -u "$CACHE_REDIS_URL" ping`. Скрипт нигде не вызывается, поэтому предполагаю, что он проверяет кеш веб-приложения
- `CHANGELOG.md:4` — добавлена запись в раздел `Unreleased`. Запись 1.4.0 (строка 7) не трогал, это историческая запись

### Proposed (not applied)
- `worker/src/config.ts:2` — `redisUrl: process.env.REDIS_URL ?? ...`. Воркер использует Redis для очереди задач, а не для кеша, поэтому переименовывать его переменную я не стал. Если переименовать, воркер молча перейдёт на `localhost` по умолчанию и потеряет очередь. Нужно ваше решение: оставить `REDIS_URL` для воркера (как сейчас) или переименовать, например, в `QUEUE_REDIS_URL` с правкой `worker/src/config.ts` и `.env`.

### Already correct / not applicable
- `config/settings.py:4` — исходное изменение, уже использует `CACHE_REDIS_URL`
- `app/cache.py:5` — уже использует `settings.CACHE_REDIS_URL`
- `app/sessions.py:5` — использует `SESSION_REDIS_URL`, не затронут
- `CHANGELOG.md:7` — историческая запись релиза 1.4.0

**Проверка:** `py_compile` для `config/settings.py`, `app/cache.py`, `app/sessions.py` прошёл. Импорт `settings` с `CACHE_REDIS_URL` работает, без неё падает с KeyError, как и было задумано. `bash -n scripts/healthcheck.sh` и разбор YAML для `docker-compose.yml`, `deploy/k8s/web-deployment.yaml`, `.github/workflows/ci.yml` прошли. Тестов в репозитории нет, поэтому `pytest` в CI не запускал.

**Searched:** весь репозиторий (кроме `.git`) · поиск `REDIS_URL` по всем файлам (код, конфиги, CI, k8s, docker-compose, скрипты, README, CHANGELOG, `.env.example`) · ручной просмотр каждого совпадения · `process.env`, `os.environ`, `settings.*` в Python и TypeScript
