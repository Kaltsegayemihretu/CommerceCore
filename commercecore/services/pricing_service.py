from commercecore.domain.products import OrderLine
from commercecore.services.discount_service import apply_member_discount
from commercecore.services.tax_service import calculate_tax
from commercecore.utilities.validation import require_count


def calculate_discounted_subtotal(lines: tuple[OrderLine, ...], member: bool) -> int:
    subtotal = 0
    for line in lines:
        quantity = require_count(line.quantity, "line quantity", 1)
        unit_cents = require_count(line.unit_cents, "unit price")
        subtotal += quantity * unit_cents
    return apply_member_discount(subtotal, member)


def calculate_order_total(lines: tuple[OrderLine, ...], member: bool) -> int:
    discounted_cents = calculate_discounted_subtotal(lines, member)
    handling = 50 if 0 < discounted_cents < 400 else 0
    return discounted_cents + calculate_tax(discounted_cents) + handling
