import { getUser } from "../api/users";

export async function loadUserCard(id: string) {
  const u = await getUser(id);
  return `<div>${u.name}</div>`;
}
