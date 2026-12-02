import pytest

from commercecore.repositories.store import Store
from commercecore.services.account_service import create_account
from commercecore.services.cart_service import add_to_cart
from commercecore.services.inventory_service import add_product


@pytest.fixture
def shop():
    store = Store()
    add_product(store, "TEA", "Tea tin", 1000, 10)
    add_product(store, "CUP", "Clay cup", 500, 4)
    return store


@pytest.fixture
def buyer(shop):
    return create_account(shop, "buyer@example.test")


@pytest.fixture
def basket(shop, buyer):
    add_to_cart(shop, buyer.id, "TEA", 2)
    return buyer.id
