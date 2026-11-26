`getUser` теперь бросает `Error("getUser failed: <status>")`, если ответ не 2xx (`!res.ok`). Стиль сообщения такой же, как в `login` в `src/api/auth.ts`. Из-за этого `loadUserCard` больше не дойдёт до `u.name` на ответе `{"error": ...}`: ошибка уйдёт вызывающему коду. Тесты и сборку я не запускал. В проекте нет тестов и `tsconfig`, а `node_modules` не установлен.

## Yokotenkai report
**Pattern:** результат `fetch` разбирается через `.json()` без проверки `res.ok`, поэтому тело ошибки возвращается как успешные данные
**Original change:** src/api/users.ts:7
**Same pattern found in 5 other places** (fixed: 4 · proposed: 1 · needs judgment: 0) · already correct: 3

### Fixed
- src/lib/http.ts:5 — в `getJson` добавлена проверка `res.ok`. Это общий хелпер, поэтому заодно закрыты `getCart` и `getWishlist` в src/api/cart.ts:3-4.
- src/api/orders.ts:5 — `listOrders` теперь бросает ошибку при не-2xx. Раньше `data.items` на теле ошибки давал `undefined`, и `OrdersPage` падал на `items.length`.
- src/api/products.ts:4 — `getProduct` переписан на `async` с проверкой `res.ok`. Раньше он возвращал `fetch(...).then(r => r.json())` без проверки.
- README.md:8 — пример «Calling the API» учил писать без проверки, в него добавлен `if (!res.ok) throw ...`.

### Proposed (not applied)
- scripts/seed.mjs:5 — после `fetch` сразу `res.json()` без проверки статуса, так что при 500 скрипт молча напечатает тело ошибки. Это вспомогательный скрипт вне `src/`, поэтому я его не менял. Предлагаю добавить `if (!res.ok) { console.error(...); process.exit(1); }`. Применить?

### Already correct / not applicable
- src/api/auth.ts:5 — `login` уже проверяет `res.ok`.
- src/api/payments.ts:6 — используется axios, он сам отклоняет промис при не-2xx.
- test/mocks/fetch.ts:2 — мок всегда возвращает `ok: true`. Это не дефект, но ветку с ошибкой он не покрывает, поэтому для теста 404 нужен мок с `ok: false`.

**Searched:** весь репозиторий кроме node_modules/ и .git/ · запросы `fetch(`, `.json()`, `res.ok`/`.ok`, `axios`, `getJson`, все вызывающие `getUser`, `listOrders`, `getProduct`, `getJson` · скрипты, README, тестовые моки

**Что изменится у вызывающих.** `getCart`, `getWishlist`, `listOrders` и `getProduct` теперь тоже бросают ошибку на не-2xx, а раньше возвращали тело ошибки. Если где-то на это полагались, нужно добавить обработку ошибок. Вызывающие `loadUserCard` и `renderOrders` в этом репозитории ошибку не перехватывают.
