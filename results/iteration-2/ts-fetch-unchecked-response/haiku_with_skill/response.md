Готово: `getUser` в `src/api/users.ts` теперь бросает ошибку при не-2xx ответе, вместо того чтобы возвращать тело ошибки как `User`.

```ts
export async function getUser(id: string): Promise<User> {
  const res = await fetch(`${API}/users/${id}`);
  if (!res.ok) {
    throw new Error(`getUser failed: ${res.status}`);
  }
  return res.json();
}
```

Сделано так же, как уже написано в `src/api/auth.ts` (`login`).

**Что важно знать:** `loadUserCard` в `src/components/UserCard.tsx` вызывает `getUser` без `try/catch`. Теперь при 404 он будет отклоняться с ошибкой, а не рисовать `undefined`. Я этот компонент не менял, потому что вы просили только про `getUser`. Если нужен fallback-UI, его стоит добавить в `UserCard` или в место, которое вызывает `loadUserCard`.

## Yokotenkai report
**Pattern:** ответ `fetch` разбирается через `.json()` без проверки `res.ok`, поэтому ошибочный HTTP-ответ попадает в код как будто это валидные данные.
**Original change:** `src/api/users.ts:6-10`
**Same pattern found in 4 other places** (fixed: 0 · proposed: 4 · needs judgment: 0) · already correct: 3

### Fixed
- Ничего дополнительно не меняю. Все правки ограничены `getUser`, как вы и просили. Остальные места ниже общие или публичные, поэтому их лучше подтвердить отдельно.

### Proposed (not applied)
- `src/lib/http.ts:4-5` — `getJson` не проверяет `res.ok`. Это общий helper, через него работают `getCart` и `getWishlist` в `src/api/cart.ts`. Исправление: та же проверка `if (!res.ok) throw ...`. Поведение изменится и для корзины, и для списка желаний, поэтому применять стоит осознанно.
- `src/api/orders.ts:4-5` — `listOrders` делает `res.json()` без проверки статуса. При 404 вернётся `data.items === undefined`, и `OrdersPage.renderOrders` упадёт на `items.length`. Предлагаю такую же проверку.
- `src/api/products.ts:3-4` — `getProduct` делает `fetch(...).then((r) => r.json())`. Нужна та же проверка `r.ok` перед разбором тела.
- `README.md:8-9` — пример в документации показывает `fetch` + `res.json()` без проверки статуса. Его стоит поправить, чтобы документация не учила старому паттерну.

### Needs judgment
- Нет.

### Already correct / not applicable
- `src/api/auth.ts:4-8` — `login` уже проверяет `res.ok` и бросает ошибку. Это эталон для исправления.
- `src/api/payments.ts:6` — `axios` по умолчанию отклоняет не-2xx ответы, так что паттерн здесь не возникает.
- `scripts/seed.mjs:4-5` — dev-скрипт, который только печатает ответ. Ничего не вычисляет на его основе, поэтому не относится к проблеме.
- `test/mocks/fetch.ts` — `okFetch` это тестовый мок, который всегда возвращает `ok: true`. Он не участвует в продакшн-коде, и тестов, которые зависят от поведения `getUser` при ошибке, в репозитории нет.

**Searched:** весь репозиторий `outputs/repo` (без `node_modules`, которого здесь нет) · `rg 'fetch\(|\.json\(\)|axios|\.ok\b|res\.status'` по всем файлам · просмотр всех `src/api/*.ts`, `src/lib/http.ts`, `src/components/*.tsx`, `README.md`, `scripts/seed.mjs`, `test/mocks/fetch.ts`.

**Тесты:** в `package.json` нет скрипта тестов и нет `tsconfig.json`, поэтому прогнать тесты или typecheck я не смог. Изменение проверено только чтением кода.
