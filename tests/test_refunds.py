import pytest

from commercecore.api.orders_api import place_order
from commercecore.api.refunds_api import approve_refund, request_refund
from commercecore.repositories.order_repository import get_order
from commercecore.services.payment_service import transaction_history
from commercecore.workflows.cancellation_workflow import cancel_order


def test_refund_request_needs_order(shop):
    with pytest.raises(ValueError):
        request_refund(shop, "unknown")


def test_customer_requests_staff_approval(shop, basket):
    order = place_order(shop, basket)
    claim = request_refund(shop, order.id, "Wrong item")
    assert (claim.status, claim.order_id, claim.reason) == ("pending", order.id, "Wrong item")
    assert len(transaction_history(shop, order.id)) == 1


def test_refund_updates_order_status(shop, basket):
    order = place_order(shop, basket)
    claim = request_refund(shop, order.id)
    assert approve_refund(shop, claim.id).status == "issued"
    assert get_order(shop, order.id).status == "refunded"


def test_refund_returns_amount_paid(shop, basket):
    order = place_order(shop, basket)
    claim = request_refund(shop, order.id)
    approve_refund(shop, claim.id)
    entries = transaction_history(shop, order.id)
    assert [entry.kind for entry in entries] == ["charge", "refund"]
    assert entries[1].amount_cents == order.total_cents


def test_cannot_approve_unknown_refund(shop):
    with pytest.raises(ValueError):
        approve_refund(shop, "unknown")


def test_duplicate_approval_cannot_pay_twice(shop, basket):
    order = place_order(shop, basket)
    claim = request_refund(shop, order.id)
    issued = approve_refund(shop, claim.id)
    assert approve_refund(shop, claim.id) == issued
    assert len(transaction_history(shop, order.id)) == 2


def test_cancelled_order_ineligible_for_refund(shop, basket):
    order = place_order(shop, basket)
    cancel_order(shop, order.id)
    with pytest.raises(ValueError):
        request_refund(shop, order.id)
