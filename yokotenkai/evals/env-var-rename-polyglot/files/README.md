# shop-web

## Configuration

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Postgres connection string |
| `REDIS_URL` | Redis used for the page/profile cache |
| `SESSION_REDIS_URL` | Separate Redis DB for user sessions |
| `DEBUG` | `1` enables debug mode |

Copy `.env.example` to `.env` and run `docker compose up`.
