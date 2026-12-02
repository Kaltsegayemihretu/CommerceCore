from commercecore.repositories.store import Store
from commercecore.services.account_service import create_account
from commercecore.services.inventory_service import add_product


def create_demo_store():
    store = Store()
    create_account(store, "ada@example.test", member=True)
    create_account(store, "sam@example.test")
    add_product(store, "MUG", "Stoneware mug", 2000, 4, threshold=2)
    add_product(store, "TEA", "Breakfast tea", 1250, 8)
    return store
