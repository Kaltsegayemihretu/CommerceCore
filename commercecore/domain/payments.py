from dataclasses import dataclass


@dataclass(frozen=True)
class Payment:
    id: str
    order_id: str
    amount_cents: int
    kind: str = "charge"
