import { getJson } from "../lib/http";

export const getCart = (id: string) => getJson<{ items: string[] }>(`/carts/${id}`);
export const getWishlist = (id: string) => getJson<{ items: string[] }>(`/wishlists/${id}`);
