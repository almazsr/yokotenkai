Готово. `getUser` в `src/api/users.ts` теперь бросает ошибку при не-2xx ответе, а не возвращает тело ответа как `User`.

Изменение в `src/api/users.ts`:

```ts
export async function getUser(id: string): Promise<User> {
  const res = await fetch(`${API}/users/${id}`);
  if (!res.ok) {
    throw new Error(`getUser failed: ${res.status}`);
  }
  return res.json();
}
```

Это тот же паттерн, что уже используется в `src/api/auth.ts` (`login`).

Что это меняет:
- При 404 (или другом не-2xx) `getUser` выбрасывает `Error` с текстом `getUser failed: 404`, и `{"error": ...}` больше не попадает в `User`.
- `loadUserCard` в `src/components/UserCard.tsx` теперь получает ошибку, а не `undefined` в `u.name`. Сам `UserCard` я не менял, так что обработку ошибки (показ заглушки, повтор и т.п.) в UI, если она нужна, стоит добавить отдельно.

Проверка: в репозитории нет тестового раннера и скрипта сборки. Я прогнал `tsc --strict` на `src/api/users.ts`, ошибок в нём нет. Единственная ошибка (`process` в `src/config.ts`) связана с отсутствием `@types/node` в моей проверке, к этому изменению она не относится.
