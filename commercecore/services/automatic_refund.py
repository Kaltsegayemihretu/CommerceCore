"""Assess a proposed full refund without changing the order or moving money."""
from commercecore.domain.orders import Order
from commercecore.services.pricing_service import calculate_order_total


def evaluate_automatic_refund(order: Order) -> bool:
    if order.status != "paid" or not 0 < order.total_cents <= 5000:
        return False
    return order.total_cents == calculate_order_total(order.lines, order.member)
