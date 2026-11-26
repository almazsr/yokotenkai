Исправил `getUser`: теперь он бросает ошибку при не-2xx ответе вместо того, чтобы возвращать тело ошибки как `User`.

**Изменение в `src/api/users.ts`:**

```ts
export async function getUser(id: string): Promise<User> {
  const res = await fetch(`${API}/users/${id}`);
  if (!res.ok) {
    throw new Error(`getUser failed: ${res.status}`);
  }
  return res.json();
}
```

Такая же проверка `res.ok` уже была в `src/api/auth.ts`, я применил ее по тому же образцу.

Заодно нашел тот же дефект в других местах и исправил их (см. отчет ниже). Одно заметное последствие: `UserCard`, `OrdersPage`, `getCart` и `getWishlist` теперь получают rejected promise при ошибке сервера, а не "тихо" битые данные. Вызовы в этих местах не обернуты в `try/catch`, поэтому ошибка дойдет до вызывающего кода. Если нужно показывать пользователю сообщение об ошибке, это стоит добавить в UI.

## Yokotenkai report
**Pattern:** `fetch` не отклоняет промис на 4xx/5xx, а тело ответа парсится (`res.json()`) без проверки `res.ok`, поэтому тело ошибки возвращается как ожидаемый тип.
**Original change:** `src/api/users.ts:6`
**Same pattern found in 5 other places** (fixed: 5 · proposed: 0 · needs judgment: 0) · already correct: 3

### Fixed
- `src/api/orders.ts:5` — `listOrders`: добавлена проверка `res.ok`, иначе `data.items` читался из тела ошибки
- `src/api/products.ts:3` — `getProduct`: была цепочка `fetch(...).then((r) => r.json())` без проверки; переписано в `async` с проверкой `res.ok`
- `src/lib/http.ts:4` — `getJson`: добавлена проверка `res.ok`. Это общий хелпер, поэтому исправление также покрывает `getCart` и `getWishlist` в `src/api/cart.ts`
- `scripts/seed.mjs:5` — проверка `res.ok` перед выводом ответа; при ошибке скрипт падает с исключением
- `README.md:7` — пример в документации показывал тот же небезопасный паттерн; добавлена проверка и пояснение, почему она нужна

### Proposed (not applied)
- нет

### Needs judgment
- нет

### Already correct / not applicable
- `src/api/auth.ts:5` — уже проверяет `res.ok` и бросает ошибку (это образец для остальных исправлений)
- `src/api/payments.ts:4` — использует `axios`, который по умолчанию отклоняет промис на non-2xx
- `test/mocks/fetch.ts:2` — тестовый мок с `ok: true`, не является реальным вызовом API

**Searched:** весь репозиторий (`/home/user/yokotenkai-workspace/iteration-3/ts-fetch-unchecked-response/haiku_with_skill/run-3/outputs/repo`) · поиск `fetch(`, `.json()`, `res.ok`, `.ok)`, `.then((r) => r.json())` в `*.ts`, `*.tsx`, `*.js`, `*.mjs` и `README.md`; поиск вызовов всех затронутых функций (`getUser`, `listOrders`, `getProduct`, `getJson`, `getCart`, `getWishlist`) · исключены: `node_modules` (в репозитории отсутствует).

**Проверка:** `tsc --noEmit --strict` по затронутым TypeScript-файлам прошел; единственная ошибка (`Cannot find name 'process'` в `src/config.ts`) существовала до изменений и связана с отсутствием `@types/node`. `node --check scripts/seed.mjs` прошел. В репозитории нет тестового раннера (в `package.json` нет скрипта `test`), поэтому новых тестов я не добавлял.
