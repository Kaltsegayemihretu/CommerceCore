from commercecore.repositories.order_repository import get_order
from commercecore.services.notification_service import notify_customer


def track_shipment(store, order_id):
    order = get_order(store, order_id)
    if order.tracking is None:
        raise ValueError("Order has not shipped")
    return order.tracking


def send_shipping_notice(store, order):
    notify_customer(store, order.customer_id, f"Track order {order.id} with {order.tracking}")
