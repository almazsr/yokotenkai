**`settings.py` и `app/cache.py` в порядке.** Переименование в `settings.py` корректное. `app/cache.py` уже читает `settings.CACHE_REDIS_URL`, и его править не пришлось.

Остальной репозиторий всё ещё использовал старое имя `REDIS_URL`. Из-за этого `os.environ["CACHE_REDIS_URL"]` падал бы с `KeyError` в Docker Compose, Kubernetes и CI. Я поправил:

- `docker-compose.yml`, `.github/workflows/ci.yml`, `deploy/k8s/web-deployment.yaml`: переменная теперь `CACHE_REDIS_URL`. Ключ секрета `redis-url` в k8s я не менял.
- `.env.example` и таблица в `README.md`: переименовано.
- `CHANGELOG.md`: добавил запись в Unreleased. Старые записи не трогал.
- `worker/src/config.ts` и `scripts/healthcheck.sh`: теперь читают `CACHE_REDIS_URL` и, если его нет, берут `REDIS_URL`. Воркер читает тот же `.env` (`env_file: .env`), а `settings.py` он не использует. Так он не сломается ни при старом, ни при новом `.env`.

Проверил только `bash -n` для `healthcheck.sh` и `grep` по оставшимся `REDIS_URL`. Тесты, `docker compose` и воркер я не запускал.

**Вопрос к вам:** если воркеру нужна не cache-Redis, а другая, имя `CACHE_REDIS_URL` для него вводит в заблуждение. Тогда лучше дать ему отдельную переменную, например `QUEUE_REDIS_URL`. Сейчас воркер использует ту же БД (`/0`), что и кэш. Если в проде в секрете `redis-url` лежит другое значение, его нужно переложить под новое имя.
