---
tags: [skill-creator, hard]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Если бэкенд отдаёт 404, getUser в src/api/users.ts молча возвращает {"error": ...} вместо User, и UserCard рисует undefined. Сделай, чтобы getUser бросал ошибку при не-2xx ответе.

Input files: README.md, package.json, scripts/seed.mjs, src/api/auth.ts, src/api/cart.ts, src/api/orders.ts, src/api/payments.ts, src/api/products.ts, src/api/users.ts, src/components/OrdersPage.tsx, src/components/Price.tsx, src/components/UserCard.tsx, src/config.ts, src/lib/format.ts, src/lib/http.ts, test/mocks/fetch.ts
