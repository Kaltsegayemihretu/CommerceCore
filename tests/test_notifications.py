from commercecore.api.orders_api import place_order, resend_confirmation
from commercecore.api.refunds_api import approve_refund, request_refund
from commercecore.services.audit_service import list_audit
from commercecore.workflows.fulfillment_workflow import ship_order


def test_checkout_sends_customer_confirmation(shop, buyer, basket):
    order = place_order(shop, basket)
    assert [(n.recipient, n.message) for n in shop.notices] == [
        (buyer.email, f"Order {order.id} confirmed")
    ]


def test_support_can_resend_confirmation(shop, buyer, basket):
    order = place_order(shop, basket)
    before = len(shop.notices)
    resend_confirmation(shop, order.id)
    assert len(shop.notices) == before + 1
    assert shop.notices[-1].recipient == buyer.email


def test_checkout_records_audit_event(shop, basket):
    order = place_order(shop, basket)
    assert [(event.action, event.subject_id) for event in list_audit(shop)] == [
        ("checkout.completed", order.id)
    ]


def test_refund_records_audit_event(shop, basket):
    order = place_order(shop, basket)
    refund = request_refund(shop, order.id)
    approve_refund(shop, refund.id)
    assert ("refund.issued", refund.id) in [
        (event.action, event.subject_id) for event in list_audit(shop)
    ]


def test_approved_refund_sends_credit_receipt(shop, buyer, basket):
    order = place_order(shop, basket)
    claim = request_refund(shop, order.id)
    approve_refund(shop, claim.id)
    receipt = shop.notices[-1]
    assert receipt.recipient == buyer.email
    assert claim.id in receipt.message and str(order.total_cents) in receipt.message


def test_shipment_notice_includes_tracking(shop, buyer, basket):
    order = place_order(shop, basket)
    shipment = ship_order(shop, order.id)
    assert any(notice.recipient == buyer.email and shipment.tracking in notice.message
               for notice in shop.notices)
