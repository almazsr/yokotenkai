import { API } from "../config";

export function getProduct(id: string) {
  return fetch(`${API}/products/${id}`).then((r) => r.json());
}
