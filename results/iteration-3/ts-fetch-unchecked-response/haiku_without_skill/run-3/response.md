Готово. `getUser` в `src/api/users.ts` теперь бросает ошибку при не-2xx ответе, поэтому при 404 он больше не возвращает `{"error": ...}` как `User`.

Изменение в `src/api/users.ts`:

```ts
export async function getUser(id: string): Promise<User> {
  const res = await fetch(`${API}/users/${id}`);
  if (!res.ok) {
    throw new Error(`getUser(${id}) failed with HTTP ${res.status}`);
  }
  return res.json();
}
```

Что это даёт:
- При 404 (или любом другом не-2xx) промис `getUser` отклоняется с понятным сообщением, содержащим id и статус.
- `loadUserCard` в `src/components/UserCard.tsx` получает исключение вместо объекта без `name`, поэтому больше не рисует `<div>undefined</div>`. Ошибка всплывёт к вызывающему коду, и он может её обработать.

Что не делал:
- `UserCard.tsx` не менял: обработка ошибки на уровне UI (например, показ заглушки) — отдельное решение, которое можно добавить, если нужно.
- Другие API-модули (`orders.ts`, `payments.ts` и т. д.) имеют ту же проблему с непроверенным `res.ok`, но вы просили только про `getUser`.
- Тесты не запускал: в репозитории нет `node_modules` и тестового скрипта в `package.json`.
