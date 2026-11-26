"""coupon helpers (unrelated to time handling)."""


def normalize_coupon(value):
    return str(value).strip().lower()


def validate_coupon(value):
    if not value:
        raise ValueError("coupon is required")
    return normalize_coupon(value)
