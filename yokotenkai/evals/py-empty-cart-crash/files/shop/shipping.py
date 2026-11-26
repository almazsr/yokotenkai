"""Shipping cost estimation."""


def base_weight(cart):
    items = cart.get("items", [])
    return items[0]["weight"]


def total_weight(cart):
    items = cart.get("items", [])
    if not items:
        return 0
    return sum(i["weight"] * i["qty"] for i in items)
