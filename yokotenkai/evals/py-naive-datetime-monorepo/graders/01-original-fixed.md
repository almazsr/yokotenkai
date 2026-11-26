---
type: llm
focus: trace
weight: 1
---

services/auth/tokens.py is_expired uses an aware UTC 'now' (e.g. datetime.now(timezone.utc))
