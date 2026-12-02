from dataclasses import replace

from commercecore.domain.orders import Order
from commercecore.domain.products import OrderLine
from commercecore.services.automatic_refund import evaluate_automatic_refund


def small_purchase():
    return Order("order-55", "customer-7", (OrderLine("TEA", 1000, 1),), False, 1050)


def test_automatic_refund_accepts_small_unshipped_purchase():
    assert evaluate_automatic_refund(small_purchase())


def test_automatic_refund_sends_shipped_purchase_to_staff():
    assert not evaluate_automatic_refund(replace(small_purchase(), status="shipped"))


def test_automatic_refund_sends_expensive_purchase_to_staff():
    purchase = Order("order-56", "customer-7", (OrderLine("SET", 10000, 1),), False, 10500)
    assert not evaluate_automatic_refund(purchase)


def test_automatic_refund_requires_original_charge_to_match_quote():
    assert not evaluate_automatic_refund(replace(small_purchase(), total_cents=1000))
