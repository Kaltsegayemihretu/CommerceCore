from commercecore.repositories.order_repository import save_order
from commercecore.services.account_service import get_customer
from commercecore.services.audit_service import record_checkout_event
from commercecore.services.cart_service import cart_lines, clear_cart
from commercecore.services.invoice_service import generate_invoice
from commercecore.services.notification_service import send_order_confirmation
from commercecore.services.order_service import prepare_order
from commercecore.services.payment_service import process_payment
from commercecore.workflows.fulfillment_workflow import confirm_order


def start_checkout(store, customer_id, payment_method="demo-card"):
    with store.transaction():
        customer = get_customer(store, customer_id)
        lines = cart_lines(store, customer_id)
        if not lines:
            raise ValueError("Cart is empty")
        return process_checkout(store, customer, lines, payment_method)


def process_checkout(store, customer, lines, payment_method):
    order = prepare_order(store, customer, lines)
    confirm_order(store, order)
    process_payment(store, order, payment_method)
    complete_checkout(store, order)
    clear_cart(store, customer.id)
    return order


def complete_checkout(store, order):
    save_order(store, order)
    store.invoices[order.id] = generate_invoice(order)
    send_order_confirmation(store, order)
    record_checkout_event(store, order)
