Исправил `first_item_name` в `shop/orders.py`: теперь для пустой корзины она возвращает `None` и не падает с `IndexError`.

```python
def first_item_name(cart):
    """Name of the first item in the cart (shown in the order preview).

    Returns None for an empty cart (e.g. a freshly created one).
    """
    if cart["items"]:
        return cart["items"][0]["name"]
    return None
```

Проверка тем же способом, что уже используется в `reports.preview_image`: пустая корзина даёт `None`, а непустая, как и раньше, возвращает имя первого товара. Я проверил оба случая коротким скриптом. Тестов в репозитории нет, поэтому новых я не добавлял.

**Та же проблема есть ещё в нескольких местах.** В README сказано, что `items` может быть пустым, но эти функции берут первый товар без проверки и упадут на новой корзине:

| Где | Функция | Что произойдёт на пустой корзине |
|---|---|---|
| `shop/orders.py` | `order_currency` | `IndexError` |
| `shop/billing.py` | `invoice_header` | `IndexError` |
| `shop/shipping.py` | `base_weight` | `IndexError` |
| `shop/reports.py` | `top_category` | `StopIteration` (из `next(iter(...))`) |

Их я не трогал: вы просили исправить только `first_item_name`, а что им правильно возвращать для пустой корзины, не очевидно. Например, `None` подходит для валюты или категории, а для веса, скорее всего, нужен `0`, как в `total_weight`. Скажите, какой вариант нужен, и я исправлю.
