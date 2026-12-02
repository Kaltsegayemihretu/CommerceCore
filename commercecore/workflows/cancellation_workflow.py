from commercecore.repositories.order_repository import get_order
from commercecore.repositories.refund_repository import list_refunds
from commercecore.services.audit_service import record_audit
from commercecore.services.inventory_service import release_stock
from commercecore.services.order_service import update_order_status
from commercecore.services.payment_service import refund_payment


def cancel_order(store, order_id):
    with store.transaction():
        order = get_order(store, order_id)
        if order.status != "paid":
            raise ValueError("Only an unshipped paid order can be cancelled")
        if any(refund.order_id == order.id for refund in list_refunds(store)):
            raise ValueError("This order already has a refund request")
        refund_payment(store, order, order.total_cents)
        release_stock(store, order)
        cancelled = update_order_status(store, order, "cancelled")
        record_audit(store, "order.cancelled", order.id)
        return cancelled
