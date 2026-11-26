from services.auth.passwords import hash_password, check_password


def test_roundtrip():
    d = hash_password("pw", "s")
    assert check_password("pw", "s", d)
