from dataclasses import replace

from commercecore.api.presentation import order_reference
from commercecore.repositories.refund_repository import get_refund, save_refund
from commercecore.workflows.refund_workflow import validate_refund


def request_refund(store, order_id, reason="Customer request"):
    """Open a return or settle the same request after staff authorization."""
    with store.transaction():
        return validate_refund(store, order_reference(order_id), reason)


def approve_refund(store, refund_id):
    with store.transaction():
        refund = get_refund(store, refund_id)
        if refund.status == "issued":
            return refund
        if refund.status != "pending":
            raise ValueError("Only a pending request can be approved")
        save_refund(store, replace(refund, status="approved"))
        return request_refund(store, refund.order_id, refund.reason)
