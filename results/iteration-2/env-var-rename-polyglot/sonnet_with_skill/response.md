**settings.py** в порядке: `CACHE_REDIS_URL = os.environ["CACHE_REDIS_URL"]`, а `SESSION_REDIS_URL` остался отдельным и не пострадал.

**app/cache.py** менять не пришлось. Он читает `settings.CACHE_REDIS_URL`, то есть уже работает с новым именем. Сломалось другое: во всём остальном репозитории переменная по-прежнему называлась `REDIS_URL`. Без правок `settings.py` падал бы с `KeyError: 'CACHE_REDIS_URL'` в docker-compose, CI и k8s. Я поправил эти места.

## Yokotenkai report
**Pattern:** переименование env-переменной `REDIS_URL` в `CACHE_REDIS_URL`: старое имя осталось в окружениях, скриптах и документации.
**Original change:** config/settings.py:4
**Same pattern found in 8 other places** (fixed: 7 · proposed: 0 · needs judgment: 1) · already correct: 3

### Fixed
- docker-compose.yml:6 — `REDIS_URL` → `CACHE_REDIS_URL` для сервиса web
- .github/workflows/ci.yml:9 — то же самое в env для CI
- deploy/k8s/web-deployment.yaml:14 — имя env в деплое web. Ключ секрета `redis-url` не менял.
- scripts/healthcheck.sh:3 — `redis-cli -u "$CACHE_REDIS_URL"`. Со старым именем `set -u` ронял скрипт.
- .env.example:2 — добавлен `CACHE_REDIS_URL`
- README.md:8 — строка таблицы переменных
- CHANGELOG.md — новая запись Unreleased о переименовании. Старую запись 1.4.0 не трогал, это история.

### Needs judgment
- worker/src/config.ts:2 (и .env.example:4) — worker читает `process.env.REDIS_URL` и получает его через `env_file: .env`. Если убрать `REDIS_URL` из `.env`, worker молча уйдёт на `localhost:6379/0`, а в контейнере это не тот адрес. Поэтому в `.env.example` я оставил `REDIS_URL` с комментарием. Нужно решить, что это за Redis (очередь или тот же кеш). Если один и тот же, переведите worker на `CACHE_REDIS_URL` и уберите `REDIS_URL` из `.env.example`. Если очередь отдельная, лучше дать ей собственное имя, например `QUEUE_REDIS_URL`. Не менял, потому что это другой сервис.

### Already correct / not applicable
- app/cache.py:5, app/sessions.py:5, config/settings.py:5 — используют `CACHE_REDIS_URL` и `SESSION_REDIS_URL`, всё верно

**Searched:** весь репозиторий, кроме .git · `REDIS_URL`, `redis`, `os.environ`, `process.env`, `getenv` · все `settings.*` в app/ · yaml, CI, compose, sh, ts, md. Тесты в репозитории отсутствуют, поэтому ничего не запускал.

**Важно при выкате:** в реальных окружениях и секретах переменную тоже нужно переименовать: `REDIS_URL` → `CACHE_REDIS_URL` для web.
