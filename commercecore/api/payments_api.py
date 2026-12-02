from commercecore.api.presentation import order_reference
from commercecore.repositories.order_repository import get_order
from commercecore.services.payment_service import transaction_history


def payment_statement(store, order_id):
    order = get_order(store, order_reference(order_id))
    entries = transaction_history(store, order.id)
    charged = sum(entry.amount_cents for entry in entries if entry.kind == "charge")
    credited = sum(entry.amount_cents for entry in entries if entry.kind == "refund")
    return {"order_id": order.id, "charged_cents": charged,
            "credited_cents": credited, "balance_cents": charged - credited}
