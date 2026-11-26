**settings.py** в порядке: `CACHE_REDIS_URL = os.environ["CACHE_REDIS_URL"]`, а `SESSION_REDIS_URL` не тронут.

**app/cache.py** уже использует `settings.CACHE_REDIS_URL`, так что править его не пришлось. Саму переменную `REDIS_URL` он нигде не читает.

Проблема была в другом. `os.environ["CACHE_REDIS_URL"]` без дефолта, поэтому приложение падало бы с `KeyError`, пока старое имя оставалось в окружении. Я переименовал `REDIS_URL` в `CACHE_REDIS_URL` в этих файлах:
- `deploy/k8s/web-deployment.yaml` (имя env-переменной; ключ секрета `redis-url` не менял)
- `.github/workflows/ci.yml`
- `docker-compose.yml` (сервис `web`)
- `scripts/healthcheck.sh`
- `README.md` (таблица переменных)
- `.env.example`

**Что оставил как есть:**
- `worker/src/config.ts` по-прежнему читает `REDIS_URL`. Воркер берёт переменные из `.env` через `env_file`. Если бы я убрал `REDIS_URL` из `.env.example`, воркер молча ушёл бы на `redis://localhost:6379/0`, а в контейнере это неверный адрес. Поэтому в `.env.example` теперь обе переменные, с комментарием у `REDIS_URL`. Если воркеру тоже нужно новое имя, скажи, и я поправлю `config.ts` и уберу дубль.
- `CHANGELOG.md` не менял: запись 1.4.0 историческая. Можно добавить новую запись о переименовании.

**Перед деплоем:** в окружениях, где переменные заданы вручную (секреты k8s, CI-переменные, `.env` у разработчиков), нужно завести `CACHE_REDIS_URL`. Тесты и сам проект я не запускал.
