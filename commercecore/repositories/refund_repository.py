from commercecore.domain.refunds import Refund
from commercecore.repositories.store import Store


def get_refund(store: Store, refund_id: str) -> Refund:
    refund = store.refunds.get(refund_id)
    if refund is None:
        raise ValueError(f"Unknown refund {refund_id}")
    return refund


def save_refund(store: Store, refund: Refund) -> Refund:
    store.refunds[refund.id] = refund
    return refund


def list_refunds(store: Store) -> tuple[Refund, ...]:
    return tuple(store.refunds.values())
