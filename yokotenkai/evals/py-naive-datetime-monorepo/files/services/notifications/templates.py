"""template helpers (unrelated to time handling)."""


def normalize_template(value):
    return str(value).strip().lower()


def validate_template(value):
    if not value:
        raise ValueError("template is required")
    return normalize_template(value)
