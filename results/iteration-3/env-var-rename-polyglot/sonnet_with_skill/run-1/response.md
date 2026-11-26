**settings.py проверен, `app/cache.py` править не пришлось.** `config/settings.py:4` корректен: `CACHE_REDIS_URL = os.environ["CACHE_REDIS_URL"]`. `app/cache.py:5` уже читает `settings.CACHE_REDIS_URL`, потому что обращается к имени константы, а не к env-переменной. Тесты не запускал: в репозитории их нет.

Переименование осталось незавершённым в окружении, где web-приложение получает переменную, поэтому я поправил эти места. Без этого `os.environ["CACHE_REDIS_URL"]` упал бы с `KeyError` при старте.

## Yokotenkai report
**Pattern:** env-переменная `REDIS_URL` для кеша web-приложения переименована в `CACHE_REDIS_URL`, а остальные места, которые её задают или читают, остались со старым именем.
**Original change:** config/settings.py:4
**Same pattern found in 8 other places** (fixed: 7 · proposed: 0 · needs judgment: 1) · already correct: 4

### Fixed
- docker-compose.yml:6: `REDIS_URL` -> `CACHE_REDIS_URL` у сервиса web
- .github/workflows/ci.yml:9: то же, иначе CI падает на `KeyError`
- deploy/k8s/web-deployment.yaml:14: `name: REDIS_URL` -> `CACHE_REDIS_URL`. Ключ секрета `redis-url` не менял.
- scripts/healthcheck.sh:3: `$REDIS_URL` -> `$CACHE_REDIS_URL`
- README.md:8: строка таблицы переменных
- .env.example:2: добавлен `CACHE_REDIS_URL`; `REDIS_URL` оставлен с комментарием, что он нужен worker'у
- CHANGELOG.md: добавлена запись Unreleased. Запись 1.4.0 с `REDIS_URL` не трогал, это история.

### Needs judgment
- worker/src/config.ts:2: worker читает `process.env.REDIS_URL` для подключения очереди (`worker/src/queue.ts:4`) и получает переменные через `env_file: .env`. Это не кеш, поэтому я не переименовывал его, иначе очередь молча перешла бы на дефолт. Если хотите единое имя, скажите, как назвать переменную для очереди (например `QUEUE_REDIS_URL`), и поменяю config.ts, .env.example и compose.

### Already correct / not applicable
- app/cache.py:5, config/settings.py:5, app/sessions.py:5 и `SESSION_REDIS_URL` во всех конфигах: относятся к другой переменной.

**Searched:** весь репозиторий кроме .git · `REDIS_URL` (точное совпадение, затем отдельно `SESSION_`/`CACHE_` варианты) · все использования `settings.*` в app/ · `redis` в app/ и worker/ · конфиги, CI, k8s, скрипты, README, CHANGELOG

**Деплой:** в реальных окружениях (k8s, CI-секреты) переменную нужно переименовать так же, иначе web не стартует.
