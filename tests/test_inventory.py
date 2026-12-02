import pytest

from commercecore.api.orders_api import place_order
from commercecore.domain.orders import Order
from commercecore.domain.products import OrderLine
from commercecore.services.account_service import create_account
from commercecore.services.cart_service import add_to_cart, cart_lines
from commercecore.services.inventory_service import (
    add_product, list_products, release_stock, reserve_stock, update_inventory,
)


def test_catalog_sorted_by_sku(shop):
    assert [item.sku for item in list_products(shop)] == ["CUP", "TEA"]


def test_duplicate_sku_keeps_original_price_and_stock(shop):
    original = shop.products["TEA"]
    with pytest.raises(ValueError, match="already exists"):
        add_product(shop, "TEA", "Replacement", 3000, 5)
    assert shop.products["TEA"] == original


def test_catalog_price_must_be_positive(shop):
    with pytest.raises(ValueError, match="unit price"):
        add_product(shop, "GIFT", "Gift", 0, 1)


def test_reservation_rolls_back_prior_line_when_later_sku_sells_out(shop, buyer):
    lines = (OrderLine("TEA", 1000, 9), OrderLine("CUP", 500, 5))
    order = Order("order-0001", buyer.id, lines, False, 12075)
    with pytest.raises(ValueError, match="Not enough stock"):
        reserve_stock(shop, order)
    assert shop.products["TEA"].stock == 10
    assert shop.products["CUP"].stock == 4
    assert shop.notices == []


def test_release_returns_only_reserved_units(shop, buyer):
    order = Order("order-0001", buyer.id, (OrderLine("CUP", 500, 2),), False, 1050)
    reserve_stock(shop, order)
    assert shop.products["CUP"].stock == 2
    release_stock(shop, order)
    assert shop.products["CUP"].stock == 4
    assert shop.products["TEA"].stock == 10


def test_stock_increase_preserves_catalog_fields(shop):
    product = update_inventory(shop, "TEA", 5)
    assert (product.stock, product.unit_cents, product.name) == (15, 1000, "Tea tin")


def test_fractional_stock_adjustment_rejected(shop):
    with pytest.raises(ValueError, match="whole number"):
        update_inventory(shop, "TEA", -0.5)
    assert shop.products["TEA"].stock == 10


def test_competing_carts_cannot_purchase_the_same_remaining_stock(shop, buyer):
    other = create_account(shop, "second@example.test")
    add_to_cart(shop, buyer.id, "CUP", 3)
    add_to_cart(shop, other.id, "CUP", 3)
    first_order = place_order(shop, buyer.id)
    with pytest.raises(ValueError, match="Not enough stock"):
        place_order(shop, other.id)
    assert list(shop.orders) == [first_order.id]
    assert [payment.order_id for payment in shop.payments.values()] == [first_order.id]
    assert shop.products["CUP"].stock == 1
    assert cart_lines(shop, other.id) == (OrderLine("CUP", 500, 3),)
