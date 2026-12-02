from commercecore.api.presentation import order_reference
from commercecore.repositories.order_repository import get_order
from commercecore.services.audit_service import record_audit
from commercecore.services.invoice_service import generate_invoice
from commercecore.services.notification_service import send_order_confirmation
from commercecore.workflows.checkout_workflow import start_checkout


def place_order(store, customer_id, payment_method="demo-card"):
    if not isinstance(customer_id, str) or not customer_id.strip():
        raise ValueError("A customer account is required")
    return start_checkout(store, customer_id.strip(), payment_method)


def view_invoice(store, order_id):
    order = get_order(store, order_reference(order_id))
    return generate_invoice(order)


def resend_confirmation(store, order_id):
    with store.transaction():
        order = get_order(store, order_reference(order_id))
        if order.status not in ("paid", "shipped"):
            raise ValueError("Only an active purchase can be confirmed")
        send_order_confirmation(store, order)
        record_audit(store, "confirmation.resent", order.id)
