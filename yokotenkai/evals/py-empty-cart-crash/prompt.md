---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

В shop/orders.py функция first_item_name падает с IndexError, если корзина пустая (так бывает у только что созданной корзины). Почини — для пустой корзины пусть возвращает None.

Input files: shop/__init__.py, shop/orders.py, shop/billing.py, shop/shipping.py, shop/reports.py, README.md
