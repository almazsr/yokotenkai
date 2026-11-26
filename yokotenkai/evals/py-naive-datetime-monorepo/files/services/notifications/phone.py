"""phone helpers (unrelated to time handling)."""


def normalize_phone(value):
    return str(value).strip().lower()


def validate_phone(value):
    if not value:
        raise ValueError("phone is required")
    return normalize_phone(value)
