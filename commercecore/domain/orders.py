from dataclasses import dataclass
from typing import Optional

from commercecore.domain.products import OrderLine


@dataclass(frozen=True)
class Order:
    id: str
    customer_id: str
    lines: tuple[OrderLine, ...]
    member: bool
    total_cents: int
    status: str = "paid"
    tracking: Optional[str] = None
