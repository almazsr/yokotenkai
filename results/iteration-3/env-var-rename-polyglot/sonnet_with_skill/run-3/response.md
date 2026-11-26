`config/settings.py` в порядке: `CACHE_REDIS_URL` читается из `os.environ["CACHE_REDIS_URL"]`, а `SESSION_REDIS_URL` остался отдельным. `app/cache.py` менять не пришлось, он уже использует `settings.CACHE_REDIS_URL`. Тесты я не запускал, потому что в репозитории их нет.

Зато старое имя `REDIS_URL` осталось в конфигах, скриптах и доках. Из-за этого web-сервис не стартовал бы, потому что `os.environ["CACHE_REDIS_URL"]` падает с `KeyError`. Я поправил их.

## Yokotenkai report
**Pattern:** переменная окружения `REDIS_URL` переименована в `CACHE_REDIS_URL`, а потребители и поставщики старого имени остались.
**Original change:** config/settings.py:4
**Same pattern found in 6 other places** (fixed: 5 · proposed: 0 · needs judgment: 1) · already correct: 2

### Fixed
- deploy/k8s/web-deployment.yaml:14 — `name: REDIS_URL` заменено на `CACHE_REDIS_URL`. Ключ секрета `redis-url` не менял.
- .github/workflows/ci.yml:9 — в CI переменная переименована.
- docker-compose.yml:6 — переименована для сервиса `web`.
- .env.example:2 — переименована.
- scripts/healthcheck.sh:3 — `$REDIS_URL` заменено на `$CACHE_REDIS_URL`.
- README.md:8 — в таблице переменных указано новое имя.
- CHANGELOG.md — добавлена запись Unreleased о переименовании. Старую запись 1.4.0 оставил как есть, это история.

### Needs judgment
- worker/src/config.ts:2 — воркер (Node) читает `process.env.REDIS_URL`, а в docker-compose получает переменные из `.env` через `env_file`. После переименования в `.env.example` он тихо перейдёт на дефолт `redis://localhost:6379/0`, а в контейнере это не работает. Я не знаю, должна ли очередь воркера использовать тот же Redis, что и кеш. Если да, предлагаю `process.env.CACHE_REDIS_URL ?? process.env.REDIS_URL ?? "redis://localhost:6379/0"`. Если у очереди отдельный Redis, ей лучше дать собственное имя, например `QUEUE_REDIS_URL`. Скажите, какой вариант нужен.

### Already correct / not applicable
- app/cache.py:5 использует `settings.CACHE_REDIS_URL`.
- Все упоминания `SESSION_REDIS_URL` (settings, sessions.py, k8s, CI, compose, README, .env.example) не затронуты.

**Searched:** весь репозиторий кроме .git и node_modules · `REDIS`, `REDIS_URL` (без `SESSION_`), `settings.*REDIS`, `redis` в конфигах, CI, k8s, compose, скриптах, доках и worker/.

Перед деплоем нужно переименовать переменную в реальном окружении (секреты и env в проде). Старое имя там больше не читается.
