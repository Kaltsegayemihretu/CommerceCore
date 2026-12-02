from commercecore.api.presentation import order_reference
from commercecore.domain.orders import Order
from commercecore.repositories.store import Store


def get_order(store: Store, order_id: str) -> Order:
    order = store.orders.get(order_reference(order_id))
    if order is None:
        raise ValueError(f"Unknown order {order_id}")
    return order


def save_order(store: Store, order: Order) -> Order:
    store.orders[order.id] = order
    return order


def list_orders(store: Store) -> tuple[Order, ...]:
    return tuple(store.orders.values())
