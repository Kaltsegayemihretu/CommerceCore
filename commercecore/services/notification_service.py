from commercecore.domain.orders import Order
from commercecore.domain.products import Product
from commercecore.domain.records import Notice
from commercecore.repositories.customer_repository import find_customer
from commercecore.repositories.store import Store
from commercecore.utilities.validation import require_text


def notify_customer(store: Store, customer_id: str, message: str) -> Notice:
    customer = find_customer(store, customer_id)
    notice = Notice(customer.email, require_text(message, "message"))
    store.notices.append(notice)
    return notice


def send_order_confirmation(store: Store, order: Order) -> Notice:
    return notify_customer(store, order.customer_id, f"Order {order.id} confirmed")


def notify_inventory_manager(store: Store, product: Product) -> Notice:
    notice = Notice("inventory", f"Low stock: {product.sku} has {product.stock} remaining")
    store.notices.append(notice)
    return notice
