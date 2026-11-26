`getUser` в `src/api/users.ts` теперь бросает `Error("getUser failed: <status>")`, если ответ не 2xx. Так же сделан `login` в `auth.ts`. Из `getUser` в `UserCard` больше не придёт `{error: ...}`: вызов упадёт с исключением.

Проверки типов и тестов в проекте нет, поэтому я только проверил `scripts/seed.mjs` через `node --check`. Остальные правки не запускал.

Из-за этого `loadUserCard` при 404 теперь тоже бросает исключение. Если нужно показывать заглушку, ловить ошибку надо в вызывающем коде.

## Yokotenkai report
**Pattern:** результат `fetch` читается через `.json()` без проверки `res.ok`, поэтому тело ошибки принимается за данные
**Original change:** src/api/users.ts:7
**Same pattern found in 5 other places** (fixed: 5 · proposed: 0 · needs judgment: 0) · already correct: 2

### Fixed
- src/api/orders.ts:5 — добавлена проверка `res.ok`. Раньше при ошибке `listOrders` возвращал `undefined` (`data.items`).
- src/api/products.ts:4 — `.then(r => r.json())` переписан на `async` с проверкой `res.ok`.
- src/lib/http.ts:5 — в `getJson` добавлена проверка `res.ok`. Это закрывает также `getCart` и `getWishlist` в src/api/cart.ts:3-4, которые ходят через него.
- README.md:9 — пример в документации не проверял `res.ok`, добавлена проверка.
- scripts/seed.mjs:5 — при не-2xx скрипт пишет ошибку и завершается с кодом 1.

### Already correct / not applicable
- src/api/auth.ts:5 — `login` уже проверял `res.ok`, по нему я брал формат ошибки.
- src/api/payments.ts:6 — используется axios, который сам бросает исключение при не-2xx.
- test/mocks/fetch.ts — `okFetch` это тестовый хелпер, он всегда возвращает успех. Он не содержит дефекта и подходит для проверки успешного пути.

Ошибки бросаются как обычный `Error` с кодом статуса. Если нужен отдельный класс (например `HttpError` с полем `status`), его удобно завести в `src/lib/http.ts`.

**Searched:** весь репозиторий, кроме node_modules/ и .git/ · `fetch(`, `.json()`, `res.ok`, `axios` · все вызовы `getJson` · README и scripts/
