from dataclasses import replace

from commercecore.repositories.refund_repository import save_refund
from commercecore.services.audit_service import record_refund_audit
from commercecore.services.inventory_service import release_stock
from commercecore.services.notification_service import notify_customer
from commercecore.services.order_service import update_order_status
from commercecore.services.payment_service import refund_payment
from commercecore.services.pricing_service import calculate_order_total


def calculate_refund_amount(store, order, refund):
    """Cap the return credit at both current merchandise value and the price paid."""
    quote = calculate_order_total(order.lines, order.member)
    refund = replace(refund, amount_cents=min(quote, order.total_cents))
    if refund.status == "approved":
        return issue_refund(store, order, refund)
    save_refund(store, refund)
    return refund


def issue_refund(store, order, refund):
    refund_payment(store, order, refund.amount_cents)
    if order.status == "paid":
        release_stock(store, order)
    update_order_status(store, order, "refunded")
    issued = replace(refund, status="issued")
    finalize_refund(store, order, issued)
    return issued


def finalize_refund(store, order, refund):
    save_refund(store, refund)
    record_refund_audit(store, refund)
    notify_refund_customer(store, order, refund)


def notify_refund_customer(store, order, refund):
    notify_customer(store, order.customer_id,
                    f"Refund {refund.id}: {refund.amount_cents} cents credited for {order.id}")
