`app/cache.py` менять не пришлось: там уже `settings.CACHE_REDIS_URL`. `config/settings.py` тоже в порядке: `CACHE_REDIS_URL` читается через `os.environ[...]`, `SESSION_REDIS_URL` не затронут.

Проблема была в остальном репозитории. Везде, где задавали или читали старое имя `REDIS_URL`, оно осталось. Из-за этого приложение падало бы с `KeyError: 'CACHE_REDIS_URL'` при старте, а `worker` молча уходил бы на дефолтный URL. Я переименовал `REDIS_URL` в `CACHE_REDIS_URL` в этих файлах:

- `docker-compose.yml`
- `.env.example`
- `.github/workflows/ci.yml`
- `deploy/k8s/web-deployment.yaml` (имя env-переменной; ключ секрета `redis-url` не менял)
- `worker/src/config.ts`
- `scripts/healthcheck.sh`
- `README.md` (таблица переменных)
- `CHANGELOG.md` (новая запись в Unreleased; старую запись про 1.4.0 не трогал)

Тесты и сборку я не запускал.

Что нужно сделать вручную: если у тебя есть реальные окружения (prod, staging, локальный `.env`), задай там `CACHE_REDIS_URL`. Иначе `web` не стартует, а `worker` будет использовать дефолтный `redis://localhost:6379/0`.
