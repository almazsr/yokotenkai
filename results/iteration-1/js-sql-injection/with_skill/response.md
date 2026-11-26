Исправил `findUserByEmail` в `src/users.js`: email теперь передаётся параметром, а не подставляется в строку.

```js
// было
const rows = await db.query(`SELECT * FROM users WHERE email = '${email}'`);
// стало
const rows = await db.query("SELECT * FROM users WHERE email = ?", [email]);
```

В том же файле так же исправил `deleteUser`: там `id` склеивался со строкой через `+`. Найдены ещё два таких места в других файлах. Их я не менял, предлагаю исправить (см. ниже).

## Yokotenkai report
**Pattern:** входные данные вставляются в текст SQL-запроса (шаблонная строка `${...}` или склейка через `+`), а не передаются массивом параметров в `db.query(sql, params)`
**Original change:** src/users.js:4 (`findUserByEmail`)
**Same pattern found in 3 other places** (fixed: 1 · proposed: 2 · needs judgment: 0) · already correct: 3

### Fixed
- src/users.js:9 (`deleteUser`): `"DELETE FROM users WHERE id = " + id` → `"DELETE FROM users WHERE id = ?", [id]`. Это тот же файл и тот же дефект, причём в `DELETE`: при инъекции можно удалить всю таблицу.

### Proposed (not applied)
- src/orders.js:4 (`ordersForCustomer`): `` `... WHERE customer = '${customerName}' ORDER BY created_at DESC` `` → `"SELECT * FROM orders WHERE customer = ? ORDER BY created_at DESC", [customerName]`. Это другой модуль, вы просили только `users.js`, поэтому оставил на ваше решение.
- scripts/report.js:4: `"... WHERE region = '" + region + "'"` → `db.query("SELECT count(*) FROM orders WHERE region = ?", [region])`. Значение приходит из `process.argv`. Это внутренний скрипт, поэтому риск ниже, но исправление такое же механическое.

Если скажете, внесу оба исправления.

### Already correct / not applicable
- src/orders.js:8 (`orderById`): уже использует `?` и `[id]`.
- src/products.js:4 (`searchProducts`): `LIKE ?` и `[`%${term}%`]`. Интерполяция здесь только внутри значения параметра, это безопасно.
- src/users.js:13 (`listActiveUsers`): в запросе нет внешних данных.

**Searched:** весь репозиторий (`src/`, `scripts/`; документации, тестов и конфигов в нём нет). Что проверял:
- все вызовы `db.query(` / `.run(` / `.exec(` / `execute(` / `raw(`;
- SQL-строки с `${` и с конкатенацией `+`;
- упоминания `sql`/`query` в md/json/yml;
- каждый найденный вызов прочитал вручную.

**Проверка:** `node --check src/users.js` проходит. Тестов в проекте нет. Модуль `src/driver.js`, который подключается в `src/db.js`, в репозитории отсутствует, поэтому запустить запросы не получилось.
