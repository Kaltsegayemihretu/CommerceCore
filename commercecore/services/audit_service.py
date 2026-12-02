from commercecore.domain.orders import Order
from commercecore.domain.records import AuditEvent
from commercecore.domain.refunds import Refund
from commercecore.repositories.store import Store
from commercecore.utilities.validation import require_text


def record_audit(store: Store, action: str, subject_id: str) -> AuditEvent:
    event = AuditEvent(require_text(action, "action"), require_text(subject_id, "subject"))
    store.audit.append(event)
    return event


def record_checkout_event(store: Store, order: Order) -> AuditEvent:
    return record_audit(store, "checkout.completed", order.id)


def record_refund_audit(store: Store, refund: Refund) -> AuditEvent:
    return record_audit(store, "refund.issued", refund.id)


def list_audit(store: Store) -> tuple[AuditEvent, ...]:
    return tuple(store.audit)
