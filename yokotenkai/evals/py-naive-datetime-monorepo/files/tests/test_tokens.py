from datetime import datetime, timedelta
from types import SimpleNamespace

from services.auth.tokens import is_expired


def make_token(minutes):
    return SimpleNamespace(expires_at=datetime.now() + timedelta(minutes=minutes))


def test_fresh_token_not_expired():
    assert not is_expired(make_token(5))


def test_old_token_expired():
    assert is_expired(make_token(-5))
