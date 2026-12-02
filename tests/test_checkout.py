import pytest

from commercecore.api.orders_api import place_order, view_invoice
from commercecore.repositories.order_repository import get_order
from commercecore.services.account_service import create_account
from commercecore.services.cart_service import add_to_cart, cart_lines
from commercecore.services.payment_service import transaction_history
from commercecore.workflows.checkout_workflow import start_checkout


def test_checkout_creates_order(shop, basket):
    order = start_checkout(shop, basket)
    assert get_order(shop, order.id) == order
    assert order.status == "paid"


def test_checkout_charges_order_total(shop, basket):
    order = place_order(shop, basket)
    assert transaction_history(shop, order.id)[0].amount_cents == order.total_cents == 2100


def test_checkout_freezes_line_prices_and_quantities(shop, basket):
    order = place_order(shop, basket)
    assert [(line.sku, line.unit_cents, line.quantity) for line in order.lines] == [("TEA", 1000, 2)]


def test_checkout_applies_membership(shop):
    member = create_account(shop, "member@example.test", member=True)
    add_to_cart(shop, member.id, "TEA")
    assert place_order(shop, member.id).total_cents == 945


def test_checkout_clears_purchased_cart(shop, basket):
    place_order(shop, basket)
    assert not cart_lines(shop, basket)


def test_empty_cart_cannot_be_charged(shop, buyer):
    with pytest.raises(ValueError):
        place_order(shop, buyer.id)
    assert not transaction_history(shop)


def test_unknown_customer_cannot_check_out(shop):
    with pytest.raises(ValueError):
        place_order(shop, "unknown")


def test_checkout_two_products(shop, basket):
    add_to_cart(shop, basket, "CUP", 2)
    assert place_order(shop, basket).total_cents == 3150


def test_invoice_matches_captured_amount(shop, basket):
    order = place_order(shop, basket)
    invoice = view_invoice(shop, order.id)
    assert invoice["total_cents"] == invoice["quoted_cents"] == order.total_cents


def test_invoice_requires_existing_order(shop):
    with pytest.raises(ValueError):
        view_invoice(shop, "unknown")
