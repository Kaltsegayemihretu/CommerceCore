from dataclasses import replace

from commercecore.repositories.order_repository import get_order
from commercecore.services.audit_service import record_audit
from commercecore.services.inventory_service import reserve_stock
from commercecore.services.order_service import update_order_status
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
        packed = replace(order, tracking=store.next_id("parcel"))
        shipped = update_order_status(store, packed, "shipped")
        send_shipping_notice(store, shipped)
        record_audit(store, "shipment.dispatched", order.id)
        return shipped
