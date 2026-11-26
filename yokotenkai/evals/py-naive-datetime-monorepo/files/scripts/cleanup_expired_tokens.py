"""Cron: delete expired access tokens. Usage: python scripts/cleanup_expired_tokens.py"""
from datetime import datetime


def expired(tokens):
    cutoff = datetime.now()
    return [t for t in tokens if t.expires_at < cutoff]
