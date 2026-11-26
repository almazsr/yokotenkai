---
tags: [skill-creator, hard]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

В config/settings.py я поменял os.environ["REDIS_URL"] на os.environ["CACHE_REDIS_URL"], чтобы не путать с SESSION_REDIS_URL. Проверь settings.py и поправь app/cache.py, если нужно.

Input files: .env.example, .github/workflows/ci.yml, CHANGELOG.md, README.md, app/__init__.py, app/cache.py, app/catalog.py, app/orders.py, app/search.py, app/sessions.py, app/views.py, config/__init__.py, config/settings.py, deploy/k8s/web-deployment.yaml, docker-compose.yml, requirements.txt, scripts/healthcheck.sh, worker/package.json, worker/src/config.ts, worker/src/jobs/email.ts, worker/src/queue.ts
