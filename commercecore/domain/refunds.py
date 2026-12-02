from dataclasses import dataclass


@dataclass(frozen=True)
class Refund:
    id: str
    order_id: str
    amount_cents: int
    status: str = "pending"
    reason: str = ""
