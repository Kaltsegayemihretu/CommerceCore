from dataclasses import replace

import pytest

from commercecore.api.orders_api import place_order
from commercecore.domain.orders import Order
from commercecore.domain.products import OrderLine
from commercecore.services.loyalty_service import estimate_loyalty_credit
from commercecore.services.payment_service import refund_payment
from commercecore.services.pricing_service import calculate_order_total
from commercecore.workflows.fulfillment_workflow import ship_order


def test_four_dollar_basket_qualifies_for_free_handling():
    assert calculate_order_total((OrderLine("PIN", 400, 1),), False) == 420


def test_smaller_basket_keeps_handling_fee():
    assert calculate_order_total((OrderLine("PIN", 399, 1),), False) == 469


def test_shipping_checks_captured_balance(shop, basket):
    order = place_order(shop, basket)
    refund_payment(shop, order, 100)
    with pytest.raises(ValueError, match="full captured balance"):
        ship_order(shop, order.id)


def test_shipped_member_credit_is_capped():
    order = Order("order-9", "customer-4", (), True, 40000, status="shipped")
    assert estimate_loyalty_credit(order) == 500
    assert estimate_loyalty_credit(replace(order, total_cents=1000)) == 20


def test_loyalty_credit_requires_membership_and_shipment():
    order = Order("order-9", "customer-4", (), False, 4000, status="shipped")
    assert estimate_loyalty_credit(order) == 0
    assert estimate_loyalty_credit(replace(order, member=True, status="paid")) == 0
