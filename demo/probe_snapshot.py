"""Runtime policy examples, executed by the validator inside each exported revision."""
from dataclasses import replace
from pathlib import Path
import sys

from commercecore.api.orders_api import place_order
from commercecore.api.refunds_api import approve_refund, request_refund
from commercecore.domain.products import OrderLine
from commercecore.repositories.order_repository import get_order
from commercecore.seed import create_demo_store
from commercecore.services.cart_service import add_to_cart
from commercecore.services.discount_service import calculate_discount_amount
from commercecore.services.inventory_service import reserve_stock
from commercecore.services.payment_service import refund_payment
from commercecore.services.pricing_service import calculate_order_total
from commercecore.services.tax_service import calculate_tax
from commercecore.workflows.fulfillment_workflow import ship_order


def expect(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label}: observed {actual!r}, expected {expected!r}")


def purchase():
    store = create_demo_store()
    add_to_cart(store, "customer-0002", "MUG", 1)
    return store, place_order(store, "customer-0002")


def probe(version):
    expect("large basket discount", calculate_discount_amount(30000), 3000 if version < 4 else 2000)
    price = calculate_order_total((OrderLine("PIN", 450, 1),), False)
    expect("450-cent guest basket total", price, 523 if 5 <= version < 10 else 473)
    expect("tax on 15 cents", calculate_tax(15), 1 if version < 8 else 0)

    store, order = purchase()
    expect("checkout confirmation", any(n.message == f"Order {order.id} confirmed" for n in store.notices),
           version == 1)
    feature = Path("commercecore/services/automatic_refund.py")
    expect("automatic evaluator module present", feature.is_file(), version >= 3)
    if version >= 3:
        from commercecore.services.automatic_refund import evaluate_automatic_refund
        expect("small paid order qualifies", evaluate_automatic_refund(order), True)
        expect("different charge requires review", evaluate_automatic_refund(replace(order, total_cents=199)), False)
        expect("shipped order requires review", evaluate_automatic_refund(replace(order, status="shipped")), False)
        large = replace(order, lines=(OrderLine("DESK", 6000, 1),), total_cents=6300)
        expect("large order requires review", evaluate_automatic_refund(large), False)

    try:
        looked_up = get_order(store, " " + order.id + " ")
    except ValueError:
        looked_up = None
    expect("padded repository reference", looked_up, order if version >= 9 else None)
    shipment = ship_order(store, order.id)
    notice_exists = any(shipment.tracking in note.message for note in store.notices)
    expect("tracking reference delivered to customer", notice_exists, version < 10)
    claim = request_refund(store, order.id)
    issued = approve_refund(store, claim.id)
    expect("refund issued", issued.status, "issued")
    expect("refund audit record", any(e.action == "refund.issued" and e.subject_id == claim.id for e in store.audit),
           version < 7)

    store, order = purchase()
    refund_payment(store, order, 1)
    initial = store.products["MUG"].stock
    try:
        reserve_stock(store, order)
    except ValueError:
        rejected = True
    else:
        rejected = False
    expect("new reservation after a ledger credit", rejected, version >= 6)
    expect("stock after reservation attempt", store.products["MUG"].stock, initial if rejected else initial - 1)


if __name__ == "__main__":
    probe(int(sys.argv[1].split("-", 1)[0]))
