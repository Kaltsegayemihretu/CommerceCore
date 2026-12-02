# CommerceCore presenter guide

Start in the RepoTrace folder. Run `python -m repotrace samples/commercecore`, open that project, and select **Review changes → Choose two versions**. Choose the older and newer tags, then **Compare these**. The terminal commands below use the same repository from the same working directory. For a separate clone, replace `samples/commercecore` with the clone's path.

The first case establishes the reference graph. The browser requires two different versions, so use Explore code on a checkout of `01-baseline` for case 01, or use its CLI reference comparison below. For cases 02–10 choose adjacent tags. Selecting `main` instead would include a later repair.

Under **Dependencies**, select a caller and use **Read the code** to inspect its source. Under **Findings & Rules**, expand a rule and select **Read** followed by the function name. **Back to review** returns to the selected finding. **Tests** lists candidates. Run pytest independently to learn what passed.

All currency amounts below are integer cents. A Git hunk such as `-6 +6,2` means one old line starting at line 6 was replaced by two new lines starting at line 6. A zero count indicates an insertion or deletion. Run the listed diff to read the actual lines.

## 01 · Stable baseline

Run the stock shop before reviewing a change. Ada buys two mugs with a member discount, the warehouse dispatches the parcel and staff approve a refund.

```sh
git -C samples/commercecore diff --unified=0 01-baseline 01-baseline
python -m repotrace change samples/commercecore --base 01-baseline --head 01-baseline
```

**What Git shows.** The reference tree has no differences against itself. Open the checkout, refund, inventory and reporting paths and follow the real call sites.

**What to trace.** Start at `place_order` and step down to `calculate_discount_amount`. Then start at `view_invoice`, `request_refund` and `generate_sales_report` and find their routes to `calculate_order_total`.

**Why check beyond the diff.** The CLI receipt lets the audience check the business meaning of the functions on the map. It exercises one basket. The independent path checks also cover routes that this transaction does not take.

**Observed.** Both maps contain the seven-edge checkout path and the inventory, refund and reporting chains. The baseline suite passed all 76 tests. [RepoTrace evidence](MEASURED_RESULTS.md#01-baseline) · [pytest record](TEST_RESULTS.md)


## 02 · Lost customer confirmation

A developer simplifies checkout completion. The receipt and payment stay in place, but checkout stops sending the buyer's confirmation.

```sh
git -C samples/commercecore diff --unified=0 01-baseline 02-notification-disconnect
python -m repotrace change samples/commercecore --base 01-baseline --head 02-notification-disconnect
```

**What Git shows.** The checkout module loses the notification import and the `send_order_confirmation` call. The function's definition stays in the notification service.

- `commercecore/workflows/checkout_workflow.py` · `-6 +5,0`, `-33 +31,0`

**What to trace.** Compare outgoing calls of `complete_checkout` on both sides, then follow `resend_confirmation` to the same notification function. Inspect the checkout tests and the targeted inbox assertion.

**Why check beyond the diff.** Someone who only checks whether an order was created sees a successful purchase. The lost relationship tells support exactly which confirmation path to investigate.

**Observed.** The checkout-to-confirmation edge disappeared. The resend edge survived. The ordinary order-creation test passed and the targeted confirmation test failed. [RepoTrace evidence](MEASURED_RESULTS.md#02-notification-disconnect) · [pytest record](TEST_RESULTS.md)


## 03 · Unintegrated refund evaluator

An automatic refund evaluator is ready for small, unshipped purchases. Its author delivers the policy and its tests, while the staff approval workflow continues to use its original eligibility check.

```sh
git -C samples/commercecore diff --unified=0 02-notification-disconnect 03-unintegrated-refund-feature
python -m repotrace change samples/commercecore --base 02-notification-disconnect --head 03-unintegrated-refund-feature
```

**What Git shows.** A new service compares the captured amount with a current quote, subject to order status and a 5,000-cent limit. Four tests cover acceptance and the grounds for manual review.

- `commercecore/services/automatic_refund.py` · `-0,0 +1,9`
- `tests/test_automatic_refund.py` · `-0,0 +1,26`

**What to trace.** Start at the evaluator. Its tests call it and it calls pricing. Now trace the production refund entry points. A passing unit test demonstrates the policy in isolation. Integration requires a production caller.

**Why check beyond the diff.** A support agent can still approve a refund through the old route. Nothing in that successful interaction demonstrates that customers receive the new feature.

**Observed.** Both snapshot tools found the evaluator, its linked pricing call and its unit-test callers. No declared production entry point has a path to it. All four new tests passed. [RepoTrace evidence](MEASURED_RESULTS.md#03-unintegrated-refund-feature) · [pytest record](TEST_RESULTS.md)


## 04 · Deep discount change

Finance limits a member discount to 2,000 cents per order. The percentage calculation and the cap fit in one line.

```sh
git -C samples/commercecore diff --unified=0 03-unintegrated-refund-feature 04-deep-pricing-impact
python -m repotrace change samples/commercecore --base 03-unintegrated-refund-feature --head 04-deep-pricing-impact
```

**What Git shows.** One return expression in `calculate_discount_amount` adds a cap. A 30,000-cent subtotal previously qualified for 3,000 cents off and now qualifies for 2,000.

- `commercecore/services/discount_service.py` · `-6 +6`

**What to trace.** Follow all paths recorded for this case, including order preparation, invoicing, refund valuation, reporting and the second checkout route through invoice generation. Several caller files have an empty Git diff.

**Why check beyond the diff.** The seeded basket is too small to trigger the cap. The graph shows where to inspect the rule and the runtime probe supplies a basket at which it matters.

**Observed.** RepoTrace found the specified callers, including the checkout entry seven edges above the changed calculation. The policy probe confirmed the cap. [RepoTrace evidence](MEASURED_RESULTS.md#04-deep-pricing-impact) · [pytest record](TEST_RESULTS.md)


## 05 · Shared pricing change

The shop introduces a 50-cent handling charge on a positive discounted subtotal below 500 cents.

```sh
git -C samples/commercecore diff --unified=0 04-deep-pricing-impact 05-shared-service-impact
python -m repotrace change samples/commercecore --base 04-deep-pricing-impact --head 05-shared-service-impact
```

**What Git shows.** The shared order-total function adds a fee after calculating the discounted subtotal. Its API callers, report and tests have no edits.

- `commercecore/services/pricing_service.py` · `-18 +18,2`

**What to trace.** Follow four independent entries into pricing. The invoice compares a current quote with the captured charge. Refunds cap a credit at both the quote and amount paid. Reports reconcile current quotes with stored sales.

**Why check beyond the diff.** A normal two-mug purchase never meets this threshold. A tiny basket exposes the changed quote, and tracing the callers identifies the other products of that calculation.

**Observed.** All four paths appeared in RepoTrace. A 450-cent guest purchase changed from 473 to 523 cents, including tax. [RepoTrace evidence](MEASURED_RESULTS.md#05-shared-service-impact) · [pytest record](TEST_RESULTS.md)


## 06 · Inventory starts reading payments

A warehouse developer prevents a returned order from reserving stock a second time. The inventory service starts inspecting the payment ledger.

```sh
git -C samples/commercecore diff --unified=0 05-shared-service-impact 06-coupling-growth
python -m repotrace change samples/commercecore --base 05-shared-service-impact --head 06-coupling-growth
```

**What Git shows.** `reserve_stock` imports and calls `transaction_history` before reducing stock and rejects an order with a refund entry.

- `commercecore/services/inventory_service.py` · `-7,0 +8`, `-44,0 +46,2`

**What to trace.** Inspect the new inventory-to-payment import, the call into transaction history, and the upstream checkout path. Discuss who should own the credited-order check.

**Why check beyond the diff.** Fresh checkouts have no credit to find. Following the new edge explains why a warehouse operation now needs payment data.

**Observed.** The module import and call appear only in the newer map. The probe created a credit first and confirmed that a subsequent reservation left stock unchanged. [RepoTrace evidence](MEASURED_RESULTS.md#06-coupling-growth) · [pytest record](TEST_RESULTS.md)


## 07 · Lost refund audit event

A refund cleanup retains the customer receipt and credit, but drops the refund audit event that staff use for reconciliation.

```sh
git -C samples/commercecore diff --unified=0 06-coupling-growth 07-audit-disconnect
python -m repotrace change samples/commercecore --base 06-coupling-growth --head 07-audit-disconnect
```

**What Git shows.** `finalize_refund` loses the import and call to `record_refund_audit`. It still saves the refund and notifies the shopper.

- `commercecore/services/refund_service.py` · `-4 +3,0`, `-34 +32,0`

**What to trace.** Compare the refund completion edges. Follow `complete_checkout` through `record_checkout_event` to see that audit recording still works elsewhere.

**Why check beyond the diff.** A shopper sees their credit. The missing staff record is visible when the audit stream is checked separately.

**Observed.** The old-only refund audit edge and surviving receipt path were both confirmed. The audit test newly failed. The checkout-confirmation failure was already present. [RepoTrace evidence](MEASURED_RESULTS.md#07-audit-disconnect) · [pytest record](TEST_RESULTS.md)


## 08 · Indirect test impact

The tax policy waives charges on taxable subtotals below 20 cents. The developer touches the calculator alone.

```sh
git -C samples/commercecore diff --unified=0 07-audit-disconnect 08-indirect-test-impact
python -m repotrace change samples/commercecore --base 07-audit-disconnect --head 08-indirect-test-impact
```

**What Git shows.** `calculate_tax` keeps integer percentage rounding and returns zero for the newly exempt amounts. The application entry points and all tests stay in place.

- `commercecore/services/tax_service.py` · `-6 +6,2`

**What to trace.** Start with the directly connected tax tests, then inspect checkout and report tests several calls away. Compare the default shortlist with all evidence and the independently authored list of tests.

**Why check beyond the diff.** The usual order has the same tax. Even a test which exits on an invalid order has a static route through a function whose remaining branches reach tax. That route is a reason to inspect the test.

**Observed.** The 15-cent probe changed from one cent to zero tax. RepoTrace found 46 of 46 statically connected tests with zero additional candidates. The first 20 cover 43.5% of that set. Neither inherited failure originated in this tax change. [RepoTrace evidence](MEASURED_RESULTS.md#08-indirect-test-impact) · [pytest record](TEST_RESULTS.md)


## 09 · Repository starts calling the API

To accept references copied from receipts, the order repository reuses the API's input formatter.

```sh
git -C samples/commercecore diff --unified=0 08-indirect-test-impact 09-layering-drift
python -m repotrace change samples/commercecore --base 08-indirect-test-impact --head 09-layering-drift
```

**What Git shows.** `get_order` now imports and calls `commercecore.api.presentation.order_reference` before accessing the order dictionary.

- `commercecore/repositories/order_repository.py` · `-0,0 +1`, `-6 +7`

**What to trace.** Compare module directions and follow callers from shipment tracking, cancellation and refund validation. The architecture guide defines the rule that a repository should be usable without importing the API.

**Why check beyond the diff.** Clean references from normal checkout still work. A space-padded reference demonstrates the new behavior. The changed dependency also matters to callers outside the API.

**Observed.** Both graphs confirmed the new repository-to-API dependency. The probe established that a padded reference resolves in the newer tag. The architectural judgment uses the documented layer rule. [RepoTrace evidence](MEASURED_RESULTS.md#09-layering-drift) · [pytest record](TEST_RESULTS.md)


## 10 · Combined agent review

An agent revises small-order benefits and shipment reconciliation in one commit. Review the payment guard, customer messages, shared pricing, proposed credit and tests as separate concerns.

```sh
git -C samples/commercecore diff --unified=0 09-layering-drift 10-combined-review
python -m repotrace change samples/commercecore --base 09-layering-drift --head 10-combined-review
```

**What Git shows.** Shipment now checks the ledger balance and loses the tracking-message call. The small-basket threshold becomes 400 cents. The new loyalty estimator has dedicated tests and no production caller. Pricing and shipment variables receive clearer names. Five tests cover fees, credits and the dispatch guard.

- `commercecore/services/loyalty_service.py` · `-0,0 +1,9`
- `commercecore/services/pricing_service.py` · `-17,3 +17,3`
- `commercecore/workflows/fulfillment_workflow.py` · `-7 +7`, `-29,3 +29,7`, `-33 +37`
- `tests/test_order_benefits.py` · `-0,0 +1,38`

**What to trace.** Start with the threshold finding under Findings & Rules. Read the pricing source and return to the review. Then inspect the shipment call changes, the payment import and callers of `estimate_loyalty_credit`. Compare pricing paths from the four workflow entries.

**Why check beyond the diff.** The parcel still has a tracking number, and a general shipped-status message is still sent. Only reading the buyer's inbox for the actual tracking reference exposes the missing dispatch message. Earlier checkout and audit issues are already present in the base.

**Observed.** RepoTrace's browser showed the 500-to-400 finding. Opening it displayed the pricing source, and Back to review returned to the selected finding. The two-map comparison confirmed the new ledger path, removed tracking call and disconnected helper. All five new tests passed. An existing tracking-notice test newly failed. [RepoTrace evidence](MEASURED_RESULTS.md#10-combined-review) · [pytest record](TEST_RESULTS.md)
