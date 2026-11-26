"""username helpers (unrelated to time handling)."""


def normalize_username(value):
    return str(value).strip().lower()


def validate_username(value):
    if not value:
        raise ValueError("username is required")
    return normalize_username(value)
