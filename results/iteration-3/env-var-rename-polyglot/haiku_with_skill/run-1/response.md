## Итог

`config/settings.py` уже читает `CACHE_REDIS_URL`, а `app/cache.py` уже использует `settings.CACHE_REDIS_URL`. Поэтому `app/cache.py` менять не потребовалось.

Но переименование ломает все места, где веб-приложению передаётся `REDIS_URL`: без `CACHE_REDIS_URL` импорт `config.settings` падает с `KeyError` (проверено). Я поправил эти места по всему репозиторию.

## Yokotenkai report
**Pattern:** веб-приложение читает переменную окружения кэша под именем, которое было переименовано (`REDIS_URL` -> `CACHE_REDIS_URL`); все места, где задаётся старое имя для веба, теперь не работают.
**Original change:** config/settings.py:4
**Same pattern found in 9 other places** (fixed: 6 · proposed: 1 · needs judgment: 2) · already correct: 9

### Fixed
- docker-compose.yml:6 — `REDIS_URL` -> `CACHE_REDIS_URL` для сервиса `web`
- deploy/k8s/web-deployment.yaml:14 — имя env-переменной `REDIS_URL` -> `CACHE_REDIS_URL` (значение по-прежнему берётся из секрета `redis-url`)
- .github/workflows/ci.yml:9 — `REDIS_URL` -> `CACHE_REDIS_URL` для тестов
- .env.example:2 — добавлен `CACHE_REDIS_URL`; `REDIS_URL` оставлен на строке 4 с комментарием, потому что worker берёт его из `.env` (`env_file`)
- README.md:8-10 — таблица переменных: `CACHE_REDIS_URL` (кэш, обязательна), `REDIS_URL` (очередь worker)
- CHANGELOG.md:3-4 — новая секция `Unreleased` с описанием переименования; запись 1.4.0 не менял, она историческая

### Proposed (not applied)
- deploy/k8s/web-deployment.yaml:15 — `secretKeyRef.key: redis-url` можно переименовать в `cache-redis-url`, чтобы имя секрета совпадало с новой переменной. Это требует изменить сам Kubernetes Secret в кластере, поэтому я не трогал его.

### Needs judgment
- scripts/healthcheck.sh:3 — `redis-cli -u "$REDIS_URL" ping` пингует Redis, но неясно, какой именно: кэш или очередь worker. Если это проверка веба, нужно `CACHE_REDIS_URL`; если worker, оставить `REDIS_URL`. Я не стал угадывать.
- worker/src/config.ts:2 — worker использует `REDIS_URL` для очереди (BullMQ), а не для кэша. Рекомендую оставить как есть. Если очередь и кэш указывают на один Redis, это стоит подтвердить.

### Already correct / not applicable
- app/cache.py:5 — уже использует `CACHE_REDIS_URL`
- config/settings.py:5, app/sessions.py:5, docker-compose.yml:7, ci.yml:10, .env.example:5 — `SESSION_REDIS_URL` не затронут
- CHANGELOG.md:7 — историческая запись 1.4.0 про `REDIS_URL`, оставлена намеренно
- app/views.py — использует клиент кэша, env-переменных не читает
- requirements.txt — пакет `redis`, не переменная окружения

**Проверки:** `config.settings` импортируется с `CACHE_REDIS_URL` и падает с `KeyError` без неё (python3 -I). Тестов в репозитории нет, поэтому `pytest` в CI не запускал.

**Важно для выкладки:** образ веба и env-переменная в Deployment должны обновляться вместе. Старый образ читает `REDIS_URL`, новый требует `CACHE_REDIS_URL`; если выкатить только манифест, веб упадёт при старте.

**Searched:** весь репозиторий без `.git` · `grep -rn -i 'REDIS_URL|redis'` · все использования `cache` в py/ts/sh/yml/md · `grep -rn REDIS_URL` после правок
