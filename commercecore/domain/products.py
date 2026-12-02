from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    unit_cents: int
    stock: int
    threshold: int = 2


@dataclass(frozen=True)
class OrderLine:
    """The unit price agreed at checkout survives later catalog changes."""

    sku: str
    unit_cents: int
    quantity: int
