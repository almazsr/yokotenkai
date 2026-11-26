"""currency helpers (unrelated to time handling)."""


def normalize_currency(value):
    return str(value).strip().lower()


def validate_currency(value):
    if not value:
        raise ValueError("currency is required")
    return normalize_currency(value)
