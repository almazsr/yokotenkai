"""Invoice generation."""


def invoice_header(cart):
    first = cart["items"][0]
    return f"Invoice for {cart['customer']} ({first['currency']})"


def invoice_lines(cart):
    return [f"{i['name']} x{i['qty']}" for i in cart["items"]]
