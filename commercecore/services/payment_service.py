from typing import Optional

from commercecore.domain.orders import Order
from commercecore.domain.payments import Payment
from commercecore.repositories.payment_repository import append_payment, list_payments
from commercecore.repositories.store import Store
from commercecore.utilities.validation import require_count


def process_payment(store: Store, order: Order, payment_method: str = "demo-card") -> Payment:
    require_count(order.total_cents, "charge", 1)
    if payment_method != "demo-card":
        raise ValueError("Demo payment declined")
    with store.transaction():
        if list_payments(store, order.id):
            raise ValueError(f"Order {order.id} already has a charge")
        charge = Payment(store.next_id("payment"), order.id, order.total_cents)
        return append_payment(store, charge)


def refund_payment(store: Store, order: Order, amount_cents: int) -> Payment:
    require_count(amount_cents, "refund", 1)
    with store.transaction():
        entries = list_payments(store, order.id)
        balance = sum(entry.amount_cents if entry.kind == "charge" else -entry.amount_cents
                      for entry in entries)
        if amount_cents > balance:
            raise ValueError("Refund exceeds the remaining paid balance")
        credit = Payment(store.next_id("payment"), order.id, amount_cents, "refund")
        return append_payment(store, credit)


def transaction_history(store: Store, order_id: Optional[str] = None) -> tuple[Payment, ...]:
    return list_payments(store, order_id)
