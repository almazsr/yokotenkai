import { listOrders } from "../api/orders";

export async function renderOrders(userId: string) {
  const items = await listOrders(userId);
  return items.length;
}
