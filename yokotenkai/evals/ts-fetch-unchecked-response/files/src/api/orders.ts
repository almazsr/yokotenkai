import { API } from "../config";

export async function listOrders(userId: string) {
  const res = await fetch(`${API}/users/${userId}/orders`);
  const data = await res.json();
  return data.items;
}
