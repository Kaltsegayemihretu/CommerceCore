from commercecore.domain.products import OrderLine
from commercecore.repositories.customer_repository import find_customer
from commercecore.repositories.inventory_repository import get_product
from commercecore.repositories.store import Store
from commercecore.utilities.validation import require_count


def add_to_cart(store: Store, customer_id: str, sku: str, quantity: int = 1) -> int:
    require_count(quantity, "quantity", 1)
    with store.transaction():
        find_customer(store, customer_id)
        product = get_product(store, sku)
        cart = store.carts.setdefault(customer_id, {})
        updated = cart.get(sku, 0) + quantity
        if updated > product.stock:
            raise ValueError(f"Not enough stock for {sku}")
        cart[sku] = updated
        return updated


def cart_lines(store: Store, customer_id: str) -> tuple[OrderLine, ...]:
    find_customer(store, customer_id)
    lines = []
    for sku, quantity in store.carts.get(customer_id, {}).items():
        product = get_product(store, sku)
        lines.append(OrderLine(sku, product.unit_cents, quantity))
    return tuple(lines)


def clear_cart(store: Store, customer_id: str) -> None:
    find_customer(store, customer_id)
    store.carts.pop(customer_id, None)
