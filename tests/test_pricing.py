from commercecore.domain.products import OrderLine
from commercecore.services.discount_service import apply_member_discount, calculate_discount_amount
from commercecore.services.pricing_service import calculate_discounted_subtotal, calculate_order_total
from commercecore.services.tax_service import calculate_tax


def test_guest_pays_list_price():
    assert apply_member_discount(1500, False) == 1500


def test_member_gets_discount_on_ordinary_basket():
    assert apply_member_discount(1500, True) == 1350


def test_discount_on_empty_basket():
    assert calculate_discount_amount(0) == 0


def test_discount_rounds_half_cent_up():
    assert calculate_discount_amount(15) == 2


def test_tax_on_even_dollar():
    assert calculate_tax(1000) == 50


def test_tax_on_zero():
    assert calculate_tax(0) == 0


def test_tax_rounds_subcent_down():
    assert calculate_tax(1) == 0


def test_discounted_subtotal_combines_skus():
    lines = (OrderLine("A", 1000, 2), OrderLine("B", 500, 1))
    assert calculate_discounted_subtotal(lines, True) == 2250


def test_guest_total_includes_tax():
    assert calculate_order_total((OrderLine("A", 1000, 2),), False) == 2100


def test_member_tax_uses_discounted_amount():
    assert calculate_order_total((OrderLine("A", 1000, 2),), True) == 1890
