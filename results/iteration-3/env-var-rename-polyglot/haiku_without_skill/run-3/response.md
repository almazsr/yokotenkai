# Переименование REDIS_URL в CACHE_REDIS_URL

Проверил `config/settings.py` и `app/cache.py`.

## Что уже сделано правильно

- `config/settings.py` читает `CACHE_REDIS_URL = os.environ["CACHE_REDIS_URL"]`, а `SESSION_REDIS_URL` оставлен как был.
- `app/cache.py` уже использует `settings.CACHE_REDIS_URL`, поэтому менять его не потребовалось. Файл не изменён.

## Что осталось несогласованным

Переменная `REDIS_URL` всё ещё задана или упомянута в других местах, и приложение без `CACHE_REDIS_URL` упадёт на старте, потому что `settings.py` читает её через `os.environ[...]` без значения по умолчанию:

- `docker-compose.yml`: строка 6, `REDIS_URL: redis://redis:6379/0`.
- `.github/workflows/ci.yml`: строка 9, `REDIS_URL: redis://localhost:6379/0`. Без этого CI упадёт при импорте настроек.
- `deploy/k8s/web-deployment.yaml`: строка 14, `- name: REDIS_URL`.
- `.env.example`: строка 2, `REDIS_URL=redis://localhost:6379/0`.
- `README.md`: строка 8, описание `REDIS_URL` в таблице переменных.
- `CHANGELOG.md`: строка 4, «configure it with `REDIS_URL`».
- `scripts/healthcheck.sh`: строка 3, `redis-cli -u "$REDIS_URL" ping`.

Отдельно: `worker/src/config.ts` читает `process.env.REDIS_URL` для воркера. Если воркер должен использовать тот же кэш, его тоже нужно переключить. Если он работает с другой базой, это решение нужно принять отдельно.

Эти файлы я не менял, потому что вы просили поправить только `settings.py` и `cache.py`. Могу заменить `REDIS_URL` на `CACHE_REDIS_URL` во всех перечисленных местах, если хотите. Сообщите, нужно ли это также для воркера.
