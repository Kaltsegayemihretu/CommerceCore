from dataclasses import replace

from commercecore.domain.orders import Order
from commercecore.repositories.order_repository import save_order
from commercecore.services.notification_service import notify_customer
from commercecore.services.pricing_service import calculate_order_total


def prepare_order(store, customer, lines):
    """Fix the quantities, unit prices and membership used at the till."""
    total = calculate_order_total(lines, customer.member)
    return Order(store.next_id("order"), customer.id, tuple(lines), customer.member, total)


def update_order_status(store, order, status):
    allowed = {
        "paid": ("refunded", "cancelled", "shipped"),
        "shipped": ("refunded",),
    }
    if status not in allowed.get(order.status, ()):
        raise ValueError(f"Cannot change {order.status} order to {status}")
    updated = replace(order, status=status)
    save_order(store, updated)
    notify_customer(store, updated.customer_id, f"Order {updated.id} is {status}")
    return updated
