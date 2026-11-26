`getUser` (`src/api/users.ts:7`) теперь проверяет `res.ok` и при не-2xx бросает `Error("getUser failed: <status>")`, как это уже сделано в `login`. `loadUserCard` не ловит ошибку, поэтому при 404 она дойдёт до вызывающего кода, и `UserCard` больше не нарисует `undefined`. Тестов и сборки в проекте нет (в `package.json` только `axios`), поэтому я ничего не запускал.

## Yokotenkai report
**Pattern:** результат `fetch` парсится через `.json()` без проверки `res.ok`, поэтому 4xx/5xx тихо превращаются в «данные»
**Original change:** src/api/users.ts:7
**Same pattern found in 5 other places** (fixed: 5 · proposed: 0 · needs judgment: 0) · already correct: 3

### Fixed
- src/api/orders.ts:5 — добавлена проверка `res.ok`. Раньше при ошибке `data.items` был `undefined`, и `OrdersPage` падал на `items.length`.
- src/api/products.ts:4 — `.then(r => r.json())` переписан на `async` с проверкой `res.ok`.
- src/lib/http.ts:5 — в `getJson` добавлена проверка `res.ok`. Это закрывает и `getCart`, и `getWishlist` в `src/api/cart.ts`.
- scripts/seed.mjs:5 — скрипт сида падает с ошибкой, а не печатает тело ошибки как успех.
- README.md:8 — пример вызова API учит проверять `res.ok`, чтобы шаблон не копировали дальше.

### Already correct / not applicable
- src/api/auth.ts:5 — проверка `res.ok` уже есть.
- src/api/payments.ts:6 — `axios` сам отклоняет промис при не-2xx.
- test/mocks/fetch.ts:2 — мок всегда возвращает `ok: true`. Дефекта в нём нет, но он не проверяет сценарий ошибки. Если появятся тесты, стоит добавить `failFetch(status)`.

Что изменилось в поведении: `listOrders`, `getProduct`, `getCart`, `getWishlist` и `seed.mjs` теперь тоже бросают ошибку при не-2xx. Если где-то на них завязана обработка «пустого» ответа, её нужно будет заменить на `catch`.

**Searched:** весь репозиторий (src, test, scripts, README, package.json) · `fetch(`, `.json()`, `res.ok`, `axios`, все вызовы `getJson` · `node_modules` и `.git` исключены
