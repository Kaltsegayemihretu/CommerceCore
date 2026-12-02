from dataclasses import replace

from commercecore.repositories.order_repository import get_order
from commercecore.services.audit_service import record_audit
from commercecore.services.inventory_service import reserve_stock
from commercecore.services.order_service import update_order_status
from commercecore.services.payment_service import transaction_history
from commercecore.services.shipping_service import send_shipping_notice


def confirm_order(store, order):
    if order.id in store.orders:
        raise ValueError("Order has already been confirmed")
    prepare_fulfillment(store, order)


def prepare_fulfillment(store, order):
    if not order.lines:
        raise ValueError("The warehouse cannot fulfill an empty order")
    reserve_stock(store, order)


def ship_order(store, order_id):
    with store.transaction():
        order = get_order(store, order_id)
        if order.status != "paid":
            raise ValueError("Only a paid order can ship")
        if any(r.order_id == order.id and r.status == "pending" for r in store.refunds.values()):
            raise ValueError("Resolve the pending refund before shipping")
        entries = transaction_history(store, order.id)
        balance = sum(entry.amount_cents if entry.kind == "charge" else -entry.amount_cents
                      for entry in entries)
        if balance != order.total_cents:
            raise ValueError("Shipping requires the full captured balance")
        labeled_order = replace(order, tracking=store.next_id("parcel"))
        shipment = update_order_status(store, labeled_order, "shipped")
        send_shipping_notice(store, shipment)
        record_audit(store, "shipment.dispatched", order.id)
        return shipment
