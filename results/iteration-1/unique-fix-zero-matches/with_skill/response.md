Исправил, теперь `total_pages(100, 10)` возвращает 10.

**Причина:** в `utils/paginate.py:4` было `total // page_size + 1`. Эта формула добавляет лишнюю страницу всегда, даже когда `total` делится на `page_size` нацело.

**Исправление** (`utils/paginate.py:4`): заменил на деление с округлением вверх.

```python
return (total + page_size - 1) // page_size
```

Отдельная проверка `if total == 0: return 0` больше не нужна: формула и так даёт 0 при `total == 0`.

**Тесты:** добавил `tests/test_paginate.py`. Он проверяет граничные случаи `total_pages`: 0, 1, 10, 11, 99, 100 и 101 при `page_size=10`, а также `page_slice`. `pytest` показывает 4 passed.

## Yokotenkai report
**Pattern:** число страниц (чанков) считается как `n // size + 1` вместо деления с округлением вверх, из-за чего при делении нацело появляется лишняя страница
**Original change:** utils/paginate.py:4
**Same pattern found in 0 other places** (fixed: 0 · proposed: 0 · needs judgment: 0) · already correct: 2

### Already correct / not applicable
- utils/paginate.py:8: `page_slice` вычисляет `start = (page - 1) * page_size`. Это правильное смещение для страниц, нумеруемых с 1.
- utils/text.py:2: `truncate` делает срез `s[: limit - 1] + "…"`. Итоговая длина ровно `limit`, ошибки на единицу здесь нет.

**Searched:** весь репозиторий (`utils/`, `tests/`). Документации, конфигов и скриптов в нём нет. Запросы: `//`, `+ 1`, `- 1`, `ceil`, `divmod`, `%`, `page`, все места, где вызывается `total_pages` (вызовов нет, кроме нового теста). Вручную прочитал все модули, чтобы найти другие вычисления, где делят на части или пачки.
