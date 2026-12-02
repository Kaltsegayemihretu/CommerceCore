from dataclasses import replace

from commercecore.domain.orders import Order
from commercecore.domain.products import Product
from commercecore.repositories.inventory_repository import get_product, save_product
from commercecore.repositories.store import Store
from commercecore.services.notification_service import notify_inventory_manager
from commercecore.services.payment_service import transaction_history
from commercecore.utilities.validation import require_count, require_text


def add_product(store: Store, sku: str, name: str, unit_cents: int,
                stock: int, threshold: int = 2) -> Product:
    product = Product(require_text(sku, "SKU"), require_text(name, "name"),
                      require_count(unit_cents, "unit price", 1), require_count(stock, "stock"),
                      require_count(threshold, "low stock threshold"))
    with store.transaction():
        if product.sku in store.products:
            raise ValueError(f"Product {product.sku} already exists")
        return save_product(store, product)


def list_products(store: Store) -> tuple[Product, ...]:
    return tuple(sorted(store.products.values(), key=lambda product: product.sku))


def check_low_stock(store: Store, previous: Product, current: Product) -> None:
    if previous.stock > current.threshold >= current.stock:
        notify_inventory_manager(store, current)


def update_inventory(store: Store, sku: str, delta: int) -> Product:
    if type(delta) is not int:
        raise ValueError("Stock adjustment must be a whole number")
    with store.transaction():
        previous = get_product(store, sku)
        if previous.stock + delta < 0:
            raise ValueError(f"Not enough stock for {sku}")
        current = save_product(store, replace(previous, stock=previous.stock + delta))
        check_low_stock(store, previous, current)
        return current


def reserve_stock(store: Store, order: Order) -> None:
    with store.transaction():
        if any(entry.kind == "refund" for entry in transaction_history(store, order.id)):
            raise ValueError("A credited order cannot reserve stock again")
        for line in order.lines:
            quantity = require_count(line.quantity, "reservation quantity", 1)
            update_inventory(store, line.sku, -quantity)


def release_stock(store: Store, order: Order) -> None:
    with store.transaction():
        for line in order.lines:
            quantity = require_count(line.quantity, "released quantity", 1)
            update_inventory(store, line.sku, quantity)
