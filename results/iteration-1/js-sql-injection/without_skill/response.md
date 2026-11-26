Исправил `findUserByEmail` в `src/users.js`. Теперь email уходит параметром, а не вклеивается в SQL:

```js
async function findUserByEmail(email) {
  const rows = await db.query("SELECT * FROM users WHERE email = ?", [email]);
  return rows[0] || null;
}
```

Сигнатура и возвращаемое значение остались прежними (`rows[0] || null`), так что вызывающий код менять не нужно.

**Проверка:** в репозитории нет ни тестов, ни `package.json`, а `src/driver.js` отсутствует, поэтому на настоящей базе я это не запускал. Проверил синтаксис через `node --check` и вызвал функцию с подменённым драйвером. Строка `x' OR '1'='1` дошла до драйвера как параметр `["x' OR '1'='1"]`, а текст SQL остался `SELECT * FROM users WHERE email = ?`.

**Та же уязвимость есть ещё в трёх местах.** Их я не трогал, потому что вы просили только про `findUserByEmail`:

- `src/users.js`, `deleteUser`: `"DELETE FROM users WHERE id = " + id`. Это `DELETE`, поэтому через инъекцию можно удалить всю таблицу.
- `src/orders.js`, `ordersForCustomer`: `customer = '${customerName}'`.
- `scripts/report.js`: `region = '" + region + "'`. Значение берётся из аргумента командной строки.

Все три исправляются так же, через `?` и массив параметров. В `orderById` и `searchProducts` запросы уже параметризованы. Могу исправить и эти три места, если нужно.
