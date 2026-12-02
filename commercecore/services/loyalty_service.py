"""Preview the proposed store credit on a member's shipped purchase."""
from commercecore.domain.orders import Order
from commercecore.utilities.money import percentage_of


def estimate_loyalty_credit(order: Order) -> int:
    if not order.member or order.status != "shipped":
        return 0
    return min(percentage_of(order.total_cents, 2), 500)
