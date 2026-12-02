from dataclasses import replace

import pytest

from commercecore.api.orders_api import place_order
from commercecore.domain.orders import Order
from commercecore.domain.products import OrderLine
from commercecore.services.cart_service import add_to_cart, cart_lines
from commercecore.services.payment_service import process_payment, refund_payment, transaction_history


@pytest.fixture
def priced_order(buyer):
    return Order("order-0011", buyer.id, (OrderLine("CUP", 500, 2),), False, 1050)


def test_declined_method_does_not_create_ledger_entry(shop, priced_order):
    with pytest.raises(ValueError, match="declined"):
        process_payment(shop, priced_order, "declined-card")
    assert transaction_history(shop) == ()


def test_checkout_decline_restores_stock_alert_and_cart_for_retry(shop, buyer):
    add_to_cart(shop, buyer.id, "CUP", 3)
    with pytest.raises(ValueError, match="declined"):
        place_order(shop, buyer.id, "declined-card")
    assert shop.products["CUP"].stock == 4
    assert cart_lines(shop, buyer.id) == (OrderLine("CUP", 500, 3),)
    assert not shop.notices and not shop.audit and not shop.orders and not shop.invoices
    assert transaction_history(shop) == ()
    paid = place_order(shop, buyer.id)
    assert paid.id == "order-0001"
    assert shop.products["CUP"].stock == 1
    assert [entry.amount_cents for entry in transaction_history(shop)] == [paid.total_cents]


def test_charge_records_agreed_amount_and_order(shop, priced_order):
    charge = process_payment(shop, priced_order)
    assert (charge.order_id, charge.amount_cents, charge.kind) == ("order-0011", 1050, "charge")


def test_repeat_charge_is_rejected(shop, priced_order):
    charge = process_payment(shop, priced_order)
    with pytest.raises(ValueError, match="already has a charge"):
        process_payment(shop, priced_order)
    assert transaction_history(shop, priced_order.id) == (charge,)


def test_credit_requires_a_prior_charge(shop, priced_order):
    with pytest.raises(ValueError, match="balance"):
        refund_payment(shop, priced_order, 100)
    assert transaction_history(shop) == ()


def test_cumulative_credits_cannot_exceed_charge(shop, priced_order):
    charge = process_payment(shop, priced_order)
    first = refund_payment(shop, priced_order, 700)
    with pytest.raises(ValueError, match="balance"):
        refund_payment(shop, priced_order, 351)
    last = refund_payment(shop, priced_order, 350)
    assert transaction_history(shop, priced_order.id) == (charge, first, last)
    assert first.kind == last.kind == "refund"


def test_transaction_history_filters_other_orders(shop, priced_order):
    first = process_payment(shop, priced_order)
    second = process_payment(shop, replace(priced_order, id="order-0012"))
    assert transaction_history(shop, priced_order.id) == (first,)
    assert transaction_history(shop) == (first, second)
