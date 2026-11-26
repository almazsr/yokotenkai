import { API } from "../config";

export async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API}${path}`);
  return res.json() as Promise<T>;
}
