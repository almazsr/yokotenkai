import { API } from "../config";

export interface User { id: string; name: string }

export async function getUser(id: string): Promise<User> {
  const res = await fetch(`${API}/users/${id}`);
  return res.json();
}
