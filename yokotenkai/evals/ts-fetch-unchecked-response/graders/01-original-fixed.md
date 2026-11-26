---
type: llm
focus: trace
weight: 1
---

getUser in src/api/users.ts checks res.ok (or status) and throws on non-2xx
