from commercecore.services.refund_service import calculate_refund_amount


def check_refund_eligibility(store, order, refund):
    if order.status not in ("paid", "shipped"):
        raise ValueError("Only a paid or shipped order is eligible for a refund")
    if refund.status not in ("pending", "approved"):
        raise ValueError("The refund is already settled")
    return calculate_refund_amount(store, order, refund)
