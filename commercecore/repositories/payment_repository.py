from typing import Optional

from commercecore.domain.payments import Payment
from commercecore.repositories.store import Store


def append_payment(store: Store, payment: Payment) -> Payment:
    if payment.id in store.payments:
        raise ValueError("A transaction with that ID already exists")
    store.payments[payment.id] = payment
    return payment


def list_payments(store: Store, order_id: Optional[str] = None) -> tuple[Payment, ...]:
    return tuple(entry for entry in store.payments.values()
                 if order_id is None or entry.order_id == order_id)
