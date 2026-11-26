from datetime import datetime as dt

GRACE_DAYS = 3


def is_past_due(sub):
    """sub.renews_at is aware UTC."""
    return dt.now() > sub.renews_at


def plan_price(sub, prices):
    return prices[sub.plan]
