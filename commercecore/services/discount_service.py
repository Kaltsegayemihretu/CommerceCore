from commercecore.utilities.money import percentage_of
from commercecore.utilities.validation import require_count


def calculate_discount_amount(subtotal_cents: int) -> int:
    return min(percentage_of(subtotal_cents, 10), 2000)


def apply_member_discount(subtotal_cents: int, member: bool) -> int:
    require_count(subtotal_cents, "subtotal")
    if member:
        return subtotal_cents - calculate_discount_amount(subtotal_cents)
    return subtotal_cents
