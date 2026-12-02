import pytest

from commercecore.domain.products import OrderLine
from commercecore.services.account_service import create_account
from commercecore.services.cart_service import add_to_cart, cart_lines, clear_cart


def test_adding_a_product_twice_combines_quantities(shop, buyer):
    add_to_cart(shop, buyer.id, "CUP")
    assert add_to_cart(shop, buyer.id, "CUP", 2) == 3
    assert cart_lines(shop, buyer.id) == (OrderLine("CUP", 500, 3),)


def test_overstock_rejection_preserves_cart_quantity(shop, buyer):
    add_to_cart(shop, buyer.id, "CUP", 3)
    with pytest.raises(ValueError, match="Not enough stock"):
        add_to_cart(shop, buyer.id, "CUP", 2)
    assert cart_lines(shop, buyer.id)[0].quantity == 3
    assert shop.products["CUP"].stock == 4


def test_unknown_product_is_rejected_before_cart_creation(shop, buyer):
    with pytest.raises(ValueError, match="Unknown product"):
        add_to_cart(shop, buyer.id, "MISSING")
    assert buyer.id not in shop.carts


def test_cart_is_tied_to_an_existing_account(shop):
    with pytest.raises(ValueError, match="Unknown customer"):
        add_to_cart(shop, "customer-0042", "TEA")


def test_cart_rejects_zero_quantity(shop, buyer):
    with pytest.raises(ValueError, match="quantity"):
        add_to_cart(shop, buyer.id, "TEA", 0)


def test_clearing_cart_keeps_other_shoppers_items(shop, buyer):
    other = create_account(shop, "other@example.test")
    add_to_cart(shop, buyer.id, "TEA")
    add_to_cart(shop, other.id, "CUP")
    clear_cart(shop, buyer.id)
    assert cart_lines(shop, buyer.id) == ()
    assert cart_lines(shop, other.id) == (OrderLine("CUP", 500, 1),)
