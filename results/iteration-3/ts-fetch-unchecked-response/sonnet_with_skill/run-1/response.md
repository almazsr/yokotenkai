`getUser` в `src/api/users.ts:7` теперь бросает `Error("getUser failed: <status>")`, если `!res.ok`. Это тот же формат, что уже был в `login`. Из-за этого `loadUserCard` при 404 тоже будет отклонять промис вместо рендера `undefined`. Если нужна заглушка или сообщение в UI, обработку надо добавить в вызывающем коде (`src/components/UserCard.tsx`). Тесты и сборку не запускал: в репозитории нет ни тестового раннера, ни tsc.

## Yokotenkai report
**Pattern:** результат `fetch` разбирается через `.json()` без проверки `res.ok`, поэтому тело ошибки возвращается как успешные данные.
**Original change:** src/api/users.ts:7
**Same pattern found in 5 other places** (fixed: 5 · proposed: 0 · needs judgment: 0) · already correct: 3

### Fixed
- src/api/orders.ts:5 — добавлена проверка `res.ok`. Раньше при ошибке `data.items` был бы `undefined`.
- src/api/products.ts:4 — `getProduct` переписан на `async`/`await` с проверкой `res.ok`. Сигнатура для вызывающих не изменилась.
- src/lib/http.ts:5 — в `getJson` добавлена проверка `res.ok`. Это закрывает `getCart` и `getWishlist` в `src/api/cart.ts`.
- scripts/seed.mjs:5 — скрипт теперь падает с ошибкой при не-2xx, а не печатает тело ошибки как успех.
- README.md:9 — пример в документации показывал паттерн без проверки, добавил `if (!res.ok) throw ...`.

### Already correct / not applicable
- src/api/auth.ts:5 — `login` уже проверяет `res.ok`.
- src/api/payments.ts:6 — axios сам отклоняет промис при не-2xx.
- test/mocks/fetch.ts:2 — мок возвращает `ok: true`, так что проверка его не ломает.

**Searched:** весь репозиторий (src, scripts, test, README) · `fetch(`, `.json()`, `res.ok`, `axios`, все вызовы `getJson` и `getUser` · исключены node_modules, .git, dist
