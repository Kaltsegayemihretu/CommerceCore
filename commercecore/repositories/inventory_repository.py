from commercecore.domain.products import Product
from commercecore.repositories.store import Store


def get_product(store: Store, sku: str) -> Product:
    product = store.products.get(sku)
    if product is None:
        raise ValueError(f"Unknown product {sku}")
    return product


def save_product(store: Store, product: Product) -> Product:
    store.products[product.sku] = product
    return product
