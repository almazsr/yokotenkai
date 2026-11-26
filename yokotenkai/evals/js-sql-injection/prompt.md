---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

В src/users.js в findUserByEmail SQL-инъекция — email подставляется прямо в строку запроса. Переделай на параметризованный запрос (db.query принимает вторым аргументом массив параметров, плейсхолдер ?).

Input files: src/db.js, src/users.js, src/orders.js, src/products.js, scripts/report.js
