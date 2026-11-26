#!/usr/bin/env bash
set -euo pipefail
redis-cli -u "$REDIS_URL" ping
psql "$DATABASE_URL" -c 'select 1' >/dev/null
echo ok
