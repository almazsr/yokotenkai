// Seed local API with demo data: node scripts/seed.mjs
const API = process.env.API_URL ?? "http://localhost:8080";

const res = await fetch(`${API}/admin/seed`, { method: "POST" });
console.log(await res.json());
