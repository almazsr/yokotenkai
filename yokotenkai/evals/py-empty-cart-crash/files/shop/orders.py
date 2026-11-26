"""Order helpers."""


def first_item_name(cart):
    """Name of the first item in the cart (shown in the order preview)."""
    return cart["items"][0]["name"]


def order_currency(cart):
    """Currency of the order — all items share one currency."""
    return cart["items"][0]["currency"]


def order_total(cart):
    return sum(i["price"] * i["qty"] for i in cart["items"])
