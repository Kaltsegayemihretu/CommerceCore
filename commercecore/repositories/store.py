from contextlib import contextmanager
from threading import RLock

from commercecore.domain.customers import Customer
from commercecore.domain.orders import Order
from commercecore.domain.payments import Payment
from commercecore.domain.products import Product
from commercecore.domain.records import AuditEvent, Notice
from commercecore.domain.refunds import Refund


class Store:
    """One isolated shop. Multi-step commands share a lock and rollback point."""

    def __init__(self):
        self.customers: dict[str, Customer] = {}
        self.products: dict[str, Product] = {}
        self.carts: dict[str, dict[str, int]] = {}
        self.orders: dict[str, Order] = {}
        self.payments: dict[str, Payment] = {}
        self.refunds: dict[str, Refund] = {}
        self.invoices: dict[str, dict] = {}
        self.notices: list[Notice] = []
        self.audit: list[AuditEvent] = []
        self._sequences: dict[str, int] = {}
        self._lock = RLock()

    def next_id(self, prefix: str) -> str:
        with self._lock:
            sequence = self._sequences.get(prefix, 0) + 1
            self._sequences[prefix] = sequence
            return f"{prefix}-{sequence:04d}"

    @contextmanager
    def transaction(self):
        # Records and order lines are immutable. Cart contents need a second copy.
        with self._lock:
            snapshot = (
                self.customers.copy(), self.products.copy(),
                {key: items.copy() for key, items in self.carts.items()},
                self.orders.copy(), self.payments.copy(), self.refunds.copy(),
                {key: invoice.copy() for key, invoice in self.invoices.items()},
                self.notices.copy(), self.audit.copy(), self._sequences.copy(),
            )
            try:
                yield
            except BaseException:
                (self.customers, self.products, self.carts, self.orders, self.payments,
                 self.refunds, self.invoices, self.notices, self.audit, self._sequences) = snapshot
                raise
