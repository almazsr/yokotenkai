## Готово: `getUser` бросает ошибку при не-2xx

В `src/api/users.ts` добавлена проверка `res.ok`:

```ts
const res = await fetch(`${API}/users/${id}`);
if (!res.ok) {
  throw new Error(`getUser failed: ${res.status}`);
}
return res.json();
```

Теперь при 404 (и любом другом не-2xx ответе) `getUser` выбрасывает `Error`, а не возвращает тело ошибки как `User`.

## Yokotenkai report
**Pattern:** тело ответа парсится через `res.json()` без проверки `res.ok`, поэтому тело ошибки проходит как успешный результат нужного типа
**Original change:** src/api/users.ts:5
**Same pattern found in 6 other places** (fixed: 5 · proposed: 0 · needs judgment: 1) · already correct: 3

### Fixed
- src/api/orders.ts:4 — `listOrders`: throw при `!res.ok`
- src/api/products.ts:3 — `getProduct`: переписан на async/await с проверкой `!res.ok` (тип возвращаемого значения не изменился)
- src/lib/http.ts:4 — `getJson`: throw при `!res.ok`; этим закрываются `getCart` и `getWishlist` в src/api/cart.ts
- README.md:8 — пример в документации: добавлена проверка `res.ok`
- scripts/seed.mjs:4 — dev-скрипт: throw при `!res.ok`

### Needs judgment
- src/components/UserCard.tsx:4 — `loadUserCard` вызывает `getUser` без try/catch. Раньше выводил `<div>undefined</div>`, теперь промис отклоняется. Нужно решить, что показывать пользователю при ошибке (заглушку или сообщение). Я это не менял, потому что UI-поведение решаете вы.

### Already correct / not applicable
- src/api/auth.ts:5 — уже проверяет `res.ok` и бросает ошибку
- src/api/payments.ts:5 — axios по умолчанию отклоняет не-2xx
- src/api/cart.ts:3-4 — использует `getJson`, исправлено через src/lib/http.ts
- test/mocks/fetch.ts:1 — мок с `ok: true` для успешного сценария, не дефект

**Searched:** весь репозиторий (кроме node_modules и .git) · `fetch(`, `res.json()`, `.json()`, `.then((r) => r.json())`, `getUser`, `getJson`, `res.ok`, `.status` · все файлы в src/, scripts/, test/ и README.md

**Проверки:** `node --check scripts/seed.mjs` прошёл. `tsc --strict` по изменённым TS-файлам выдал одну ошибку в `src/config.ts:1` (нет типов Node для `process`). Она существовала до правок и к ним не относится. В репозитории нет тестового раннера и скрипта `test`, поэтому новые тесты я не добавлял.
