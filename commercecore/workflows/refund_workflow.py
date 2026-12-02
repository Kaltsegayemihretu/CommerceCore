from commercecore.domain.refunds import Refund
from commercecore.repositories.order_repository import get_order
from commercecore.repositories.refund_repository import list_refunds
from commercecore.services.eligibility_service import check_refund_eligibility


def validate_refund(store, order_id, reason):
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Please give a reason for the return")
    order = get_order(store, order_id)
    for refund in list_refunds(store):
        if refund.order_id == order.id:
            if refund.reason != reason.strip():
                raise ValueError("This order already has a refund request")
            break
    else:
        refund = Refund(store.next_id("refund"), order.id, 0, "pending", reason.strip())
    return check_refund_eligibility(store, order, refund)
