Готово: `getUser` теперь бросает ошибку при не-2xx ответе, а не возвращает тело ответа с `error` как `User`.

Что изменено в `src/api/users.ts`:

```ts
export async function getUser(id: string): Promise<User> {
  const res = await fetch(`${API}/users/${id}`);
  if (!res.ok) {
    throw new Error(`getUser failed: ${res.status}`);
  }
  return res.json();
}
```

Теперь при 404 `loadUserCard` отклоняет промис с ошибкой и не рендерит `<div>undefined</div>`. Ошибку нужно обработать на уровне вызывающего кода: сейчас `loadUserCard` ничего не перехватывает.

## Yokotenkai report
**Pattern:** ответ `fetch` разбирается через `res.json()` без проверки `res.ok`, поэтому ошибочный HTTP-ответ воспринимается как успешный результат
**Original change:** src/api/users.ts:5
**Same pattern found in 5 other places** (fixed: 5 · proposed: 0 · needs judgment: 0) · already correct: 2

### Fixed
- src/lib/http.ts:3 — `getJson` теперь бросает ошибку при `!res.ok`. Затрагивает `getCart` и `getWishlist` в src/api/cart.ts.
- src/api/orders.ts:3 — `listOrders` проверяет `res.ok` перед `res.json()`. Используется в `renderOrders` (src/components/OrdersPage.tsx).
- src/api/products.ts:3 — `getProduct` переписан на `async`/`await` с проверкой `res.ok` (раньше был `fetch(...).then((r) => r.json())`).
- scripts/seed.mjs:4 — скрипт сидирования бросает ошибку при не-2xx ответе.
- README.md:8 — пример в документации теперь содержит проверку `res.ok`, иначе он демонстрирует старый паттерн.

### Proposed (not applied)
- нет

### Needs judgment
- нет

### Already correct / not applicable
- src/api/auth.ts:4 — `login` уже проверяет `res.ok` и бросает ошибку.
- src/api/payments.ts:6 — `createPayment` использует axios, который по умолчанию отклоняет промис на не-2xx.
- test/mocks/fetch.ts:2 — `okFetch` это тестовый мок, который всегда успешен; дефекта в нём нет.

Заметка о поведении: `getJson`, `listOrders` и `getProduct` теперь тоже бросают ошибку на 4xx/5xx. Вызывающий код, который раньше получал тело ошибки как данные, будет получать исключение. В репозитории таких мест, кроме уже упомянутого `renderOrders` и `loadUserCard`, нет.

**Проверка:**
- Тестового раннера в репозитории нет, тесты не добавлялись.
- Ad-hoc проверка вне репозитория: при моке `ok: false, status: 404` `getUser` бросает `getUser failed: 404`, при `ok: true` возвращает пользователя.
- `tsc --strict` по `src/` не выдал ошибок в изменённых файлах. Единственные ошибки связаны с окружением: не установлены `axios` и типы Node.

**Searched:** весь репозиторий (node_modules отсутствует) · поиск `fetch(`, `.json()`, `axios`, `res.ok`, `.then(` · чтение всех файлов `src/`, `scripts/`, `test/`, `README.md`, `package.json`
