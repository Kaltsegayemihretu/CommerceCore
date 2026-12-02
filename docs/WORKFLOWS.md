# CommerceCore workflows

Run `python main.py demo` for a complete transaction. To inspect one step at a time, use a single Python session from the CommerceCore repository.

```python
from commercecore.seed import create_demo_store
from commercecore.services.cart_service import add_to_cart
from commercecore.api.orders_api import place_order, view_invoice
from commercecore.api.refunds_api import request_refund, approve_refund
from commercecore.api.reports_api import generate_sales_report

shop = create_demo_store()
add_to_cart(shop, "customer-0001", "MUG", 2)
order = place_order(shop, "customer-0001")
print(view_invoice(shop, order.id))
print(generate_sales_report(shop))
claim = request_refund(shop, order.id, "Wrong size")
print(claim.status)                        # pending
print(approve_refund(shop, claim.id).status)  # issued
```

## Production entry points

These are local Python application operations. Pass the same `store` instance as their first argument. The CLI calls a selection of them to replay a scenario. Functions under `services` and `workflows` listed here can also be called directly by an operator or customer-facing adapter.

| Operation | Public module and functions |
| --- | --- |
| Register and look up shoppers | `services.account_service.create_account`, `get_customer` |
| Browse products, create catalog entries, inspect or adjust stock | `services.inventory_service.list_products`, `add_product`, `update_inventory` |
| Fill, inspect or clear a cart | `services.cart_service.add_to_cart`, `cart_lines`, `clear_cart` |
| Pay, obtain an invoice, resend a confirmation | `api.orders_api.place_order`, `view_invoice`, `resend_confirmation` |
| Read customer messages | `api.accounts_api.customer_inbox` |
| Ship and track a purchase | `workflows.fulfillment_workflow.ship_order`, `services.shipping_service.track_shipment` |
| Cancel an unshipped purchase | `workflows.cancellation_workflow.cancel_order` |
| Request a credit and authorize it at the staff desk | `api.refunds_api.request_refund`, `approve_refund` |
| Read transactions and view the balance for an order | `services.payment_service.transaction_history`, `api.payments_api.payment_statement` |
| Review sales and audit records | `api.reports_api.generate_sales_report`, `services.audit_service.list_audit` |

Module paths in the table begin at `commercecore`. Run `python main.py catalog` to see the seeded stock. The CLI checkout and fulfillment examples include the warehouse's low-stock messages in `stock_alerts`.

## Baseline call paths

**Checkout and pricing.** Each arrow is a direct call in `01-baseline`. Checkout reads a nonempty cart inside a transaction. Order preparation freezes its prices. Member discounts and tax are applied in cents before the order is charged.

```text
place_order → start_checkout → process_checkout → prepare_order
  → calculate_order_total → calculate_discounted_subtotal
  → apply_member_discount → calculate_discount_amount
```

`process_checkout` also calls `confirm_order`, `process_payment`, `complete_checkout`, and `clear_cart`. Completion saves the paid order, generates an invoice, sends the order confirmation, and records the checkout audit event. Resending a confirmation reaches the same notification function through a separate production entry point.

**Shared prices.** Four callers use the same order pricing rules. The order and invoice store the original charged cents. A new invoice view includes a current quotation. Return credit is capped at both the current value of that basket and the amount originally paid. Reporting reconciles the sum of recorded sales with the sum of current quotations.

```text
place_order → start_checkout → process_checkout → prepare_order → calculate_order_total
view_invoice → generate_invoice → calculate_order_total
request_refund → validate_refund → check_refund_eligibility → calculate_refund_amount → calculate_order_total
generate_sales_report → collect_completed_orders → calculate_revenue → calculate_order_total
```

**Refund.** A customer first requests a return with a reason. An eligible paid or shipped order yields a pending refund and a quoted amount. Staff approval stores the authorization and invokes the same request path within the outer transaction. Only that authorized state proceeds from pricing into a ledger credit.

```text
approve_refund → request_refund → validate_refund → check_refund_eligibility
  → calculate_refund_amount → issue_refund → update_order_status → notify_customer
issue_refund → finalize_refund → record_refund_audit
issue_refund → finalize_refund → notify_refund_customer → notify_customer
```

The baseline sends a status update and an itemized credit notice and records the issued refund ID in the audit log. Unshipped goods return to available stock. Shipped goods retain their tracking reference and would require a separate warehouse receipt before restocking. A pending return blocks shipment and cancellation.

**Inventory and fulfillment.** A checkout reserves each SKU atomically. Crossing from above the threshold to the threshold or below sends a warehouse notice. A failed reservation or payment rolls back the entire checkout. Later, dispatch assigns a parcel reference, changes the paid order to shipped, sends the tracking notice, and records the dispatch.

```text
confirm_order → prepare_fulfillment → reserve_stock → update_inventory
  → check_low_stock → notify_inventory_manager
ship_order → send_shipping_notice → notify_customer
```

**Cancellation.** An unshipped paid order with no refund request can be cancelled. Its charge is credited, inventory is released, its status becomes cancelled, and an audit event records the decision.

**Sales reporting.** A report counts paid and shipped orders and can filter for members. It sums actual receipts, requotes the same line snapshots for comparison, and totals units. Cancelled and refunded orders leave this active-sales report. The transaction history still retains both sides of a credit.

```text
generate_sales_report → collect_completed_orders → calculate_revenue → summarize_sales → format_report
```

## Reading later revisions

Each tagged revision inherits its predecessor. Scenario 02 removes checkout's automatic confirmation and leaves manual resending available. Scenario 03 adds a separately tested automatic-refund evaluator while staff requests continue along the established approval route. Scenario 04 caps a member discount at 2,000 cents. Scenario 05 introduces a 50-cent handling charge for a positive discounted subtotal below 500 cents. Scenario 07 drops the refund's audit entry. Scenario 08 waives tax on amounts below 20 cents. These boundaries make it possible to choose baskets that exercise a particular pricing change.

Scenario 10 lowers the handling threshold to 400 cents, adds a separately tested loyalty-credit estimator and omits the shipment tracking notice. The order still gets its tracking reference and the customer still receives the general shipped status. That distinction is visible by comparing `track_shipment` with the customer's inbox. Use explicit tags when investigating a regression. The later maintenance revision on `main` restores the three missing integrations.

## Test entry points

Pytest collects `test_*` functions under `tests/`. Fixtures in `tests/conftest.py` seed an independent shop for each test. A focused service test may call pricing directly, whereas a checkout or refund test can reach the same function several layers down. Run `python -m pytest -q` in the selected revision to observe actual behavior. The [demonstration guide](../demo/DEMO_GUIDE.md) and [expected findings](../demo/EXPECTED_FINDINGS.md) record the distinction between test results and tests selected for review.
