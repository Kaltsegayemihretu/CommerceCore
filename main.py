"""Run one complete example in a fresh, deterministic in-memory shop."""
import argparse
import json
from dataclasses import asdict

from commercecore.api.accounts_api import customer_inbox
from commercecore.api.orders_api import place_order, view_invoice
from commercecore.api.payments_api import payment_statement
from commercecore.api.refunds_api import approve_refund, request_refund
from commercecore.api.reports_api import generate_sales_report
from commercecore.seed import create_demo_store
from commercecore.services.audit_service import list_audit
from commercecore.services.cart_service import add_to_cart
from commercecore.services.inventory_service import list_products
from commercecore.services.shipping_service import track_shipment
from commercecore.workflows.cancellation_workflow import cancel_order
from commercecore.workflows.fulfillment_workflow import ship_order


def run_example(command):
    store = create_demo_store()
    if command == "catalog":
        return [asdict(product) for product in list_products(store)]

    customer_id = "customer-0001"
    add_to_cart(store, customer_id, "MUG", 2)
    order = place_order(store, customer_id)
    result = {"invoice": view_invoice(store, order.id)}
    if command in ("ship", "demo"):
        ship_order(store, order.id)
        result["tracking"] = track_shipment(store, order.id)
    if command in ("report", "demo"):
        result["sales_before_returns"] = generate_sales_report(store)
    if command in ("refund", "demo"):
        claim = request_refund(store, order.id, "Return requested")
        result["request"] = asdict(claim)
        result["credit"] = asdict(approve_refund(store, claim.id))
    if command == "cancel":
        result["cancelled_order"] = asdict(cancel_order(store, order.id))

    result["statement"] = payment_statement(store, order.id)
    result["customer_inbox"] = customer_inbox(store, customer_id)
    result["stock_alerts"] = [notice.message for notice in store.notices if notice.recipient == "inventory"]
    result["audit"] = [asdict(event) for event in list_audit(store)]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", default="demo",
                        choices=("demo", "catalog", "checkout", "ship", "refund", "cancel", "report"))
    args = parser.parse_args()
    print(json.dumps(run_example(args.command), indent=2))


if __name__ == "__main__":
    main()
