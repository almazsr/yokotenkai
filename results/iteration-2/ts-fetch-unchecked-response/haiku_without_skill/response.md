Исправил `getUser` в `src/api/users.ts`: теперь при не-2xx ответе функция бросает ошибку вместо возврата тела ответа.

Изменение:

```ts
export async function getUser(id: string): Promise<User> {
  const res = await fetch(`${API}/users/${id}`);
  if (!res.ok) {
    throw new Error(`getUser failed: ${res.status}`);
  }
  return res.json();
}
```

Проверка `res.ok` сделана в том же стиле, что и в `login` из `src/api/auth.ts`. Теперь при 404 `getUser` выбрасывает исключение, и `UserCard` (`src/components/UserCard.tsx`) не получит `{"error": ...}` вместо `User`.

Что не делал:
- `UserCard` не менял. Если хочешь, чтобы он показывал сообщение об ошибке, а не падал, это нужно добавить в `loadUserCard` или в место его вызова: сейчас ошибка просто пробрасывается наверх.
- Тестов в проекте нет (в `package.json` нет тестового раннера), новый тест не добавлял.
