from datetime import datetime, timedelta

ACCESS_TTL = timedelta(minutes=15)


def is_expired(token):
    """token.expires_at is an aware UTC datetime loaded from the DB."""
    return datetime.now() >= token.expires_at


def remaining_seconds(token):
    return max(0, int((token.expires_at - token.issued_at).total_seconds()))
