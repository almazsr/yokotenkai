Проверил `config/settings.py` и `app/cache.py`. Оба файла уже в правильном состоянии, менять их не понадобилось.

- `config/settings.py` читает `CACHE_REDIS_URL = os.environ["CACHE_REDIS_URL"]`, `SESSION_REDIS_URL` отдельно, с дефолтом `redis://localhost:6379/1`.
- `app/cache.py` использует `settings.CACHE_REDIS_URL`. Старого `REDIS_URL` в Python-коде нет.
- `app/sessions.py` использует `settings.SESSION_REDIS_URL`, без изменений.

Но переименование ломает всё, что задаёт окружение, потому что `CACHE_REDIS_URL` обязательна (`os.environ[...]`). Приложение упадёт при старте, если эта переменная не задана. Места, которые ещё используют `REDIS_URL` и должны быть обновлены (я их не менял, так как вы просили только settings.py и cache.py):

- `docker-compose.yml` (сервис `web`, строка 6): `REDIS_URL: redis://redis:6379/0`. Нужно заменить на `CACHE_REDIS_URL`.
- `deploy/k8s/web-deployment.yaml` (строки 14-15): переменная `REDIS_URL` из секрета `web` / ключа `redis-url`. Нужно переименовать в `CACHE_REDIS_URL`, при необходимости и ключ секрета.
- `.github/workflows/ci.yml` (строка 9): `REDIS_URL: redis://localhost:6379/0`. Нужно заменить на `CACHE_REDIS_URL`, иначе тесты упадут на импорте настроек.
- `.env.example` (строка 2) и `README.md` (строка 8): документация переменных.
- `scripts/healthcheck.sh` (строка 3): `redis-cli -u "$REDIS_URL" ping`. Проверяет кэш, поэтому нужна `CACHE_REDIS_URL`.
- `CHANGELOG.md` (строка 4): запись 1.4.0 говорит про `REDIS_URL`. Если переименование выпускается отдельно, стоит добавить новую запись, а старую не трогать.

Не затронуто: `worker/src/config.ts` использует `REDIS_URL` для отдельного сервиса worker (TypeScript). Это другой процесс, Python-переименование на него не влияет. Если нужно, чтобы worker тоже перешёл на новое имя, это отдельное решение.

Хотите, чтобы я обновил перечисленные файлы конфигурации и документации одним изменением?
