import pytest

from commercecore.api.orders_api import place_order
from commercecore.repositories.order_repository import get_order
from commercecore.services.payment_service import transaction_history
from commercecore.services.shipping_service import track_shipment
from commercecore.workflows.cancellation_workflow import cancel_order
from commercecore.workflows.fulfillment_workflow import ship_order


def test_shipping_assigns_trackable_reference(shop, basket):
    order = place_order(shop, basket)
    shipped = ship_order(shop, order.id)
    assert shipped.status == "shipped"
    assert track_shipment(shop, order.id) == shipped.tracking


def test_unshipped_order_has_no_tracking(shop, basket):
    order = place_order(shop, basket)
    with pytest.raises(ValueError):
        track_shipment(shop, order.id)


def test_shipped_order_cannot_be_cancelled(shop, basket):
    order = place_order(shop, basket)
    ship_order(shop, order.id)
    with pytest.raises(ValueError):
        cancel_order(shop, order.id)
    assert get_order(shop, order.id).status == "shipped"


def test_cancel_paid_order_returns_payment(shop, basket):
    order = place_order(shop, basket)
    assert cancel_order(shop, order.id).status == "cancelled"
    assert transaction_history(shop, order.id)[-1].kind == "refund"


def test_cannot_ship_cancelled_order(shop, basket):
    order = place_order(shop, basket)
    cancel_order(shop, order.id)
    with pytest.raises(ValueError):
        ship_order(shop, order.id)


def test_second_cancellation_cannot_create_another_credit(shop, basket):
    order = place_order(shop, basket)
    cancel_order(shop, order.id)
    with pytest.raises(ValueError):
        cancel_order(shop, order.id)
    assert len(transaction_history(shop, order.id)) == 2
