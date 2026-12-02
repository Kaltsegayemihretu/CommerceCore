from commercecore.api.orders_api import place_order
from commercecore.api.refunds_api import approve_refund, request_refund
from commercecore.api.reports_api import generate_sales_report
from commercecore.services.cart_service import add_to_cart
from commercecore.workflows.cancellation_workflow import cancel_order
from commercecore.workflows.fulfillment_workflow import ship_order


def test_empty_report_has_no_sales(shop):
    report = generate_sales_report(shop)
    assert report["order_count"] == report["revenue_cents"] == 0


def test_paid_sale_in_report(shop, basket):
    order = place_order(shop, basket)
    report = generate_sales_report(shop)
    assert report["order_count"] == 1
    assert report["revenue_cents"] == report["quoted_cents"] == order.total_cents


def test_shipped_sale_still_counts(shop, basket):
    order = place_order(shop, basket)
    ship_order(shop, order.id)
    assert generate_sales_report(shop)["revenue_cents"] == 2100


def test_cancelled_sale_excluded(shop, basket):
    order = place_order(shop, basket)
    cancel_order(shop, order.id)
    assert generate_sales_report(shop)["order_count"] == 0


def test_refunded_sale_excluded(shop, basket):
    order = place_order(shop, basket)
    claim = request_refund(shop, order.id)
    approve_refund(shop, claim.id)
    assert generate_sales_report(shop)["revenue_cents"] == 0


def test_report_adds_separate_sales(shop, basket):
    place_order(shop, basket)
    add_to_cart(shop, basket, "CUP")
    place_order(shop, basket)
    report = generate_sales_report(shop)
    assert (report["order_count"], report["revenue_cents"]) == (2, 2625)
