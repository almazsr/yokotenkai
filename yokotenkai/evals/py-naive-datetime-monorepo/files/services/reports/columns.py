"""column helpers (unrelated to time handling)."""


def normalize_column(value):
    return str(value).strip().lower()


def validate_column(value):
    if not value:
        raise ValueError("column is required")
    return normalize_column(value)
