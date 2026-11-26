"""Analytics reports."""


def top_category(cart):
    first = next(iter(cart["items"]))
    return first["category"]


def preview_image(cart):
    if cart["items"]:
        return cart["items"][0]["image"]
    return None
