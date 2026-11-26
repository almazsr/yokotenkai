# storefront

React + TypeScript storefront.

## Calling the API

```ts
const res = await fetch(`${API}/products`);
const products = await res.json();
```

All API modules live in `src/api/`. Shared HTTP helpers are in `src/lib/http.ts`.
