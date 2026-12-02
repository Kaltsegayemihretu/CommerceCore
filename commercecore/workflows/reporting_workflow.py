from commercecore.repositories.order_repository import list_orders
from commercecore.services.reporting_service import calculate_revenue


def collect_completed_orders(store, member_only=False):
    orders = [order for order in list_orders(store)
              if order.status in ("paid", "shipped") and (not member_only or order.member)]
    return calculate_revenue(orders)
