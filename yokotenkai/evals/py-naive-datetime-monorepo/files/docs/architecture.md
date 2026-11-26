# Architecture notes

## Token expiry

Access tokens carry `expires_at` (aware UTC, from the DB). A token is expired when
`datetime.now() >= token.expires_at`. Sessions use the same rule with `last_seen + IDLE_TIMEOUT`.

## Billing

Renewal jobs run hourly and pick subscriptions whose `renews_at` is in the past.
