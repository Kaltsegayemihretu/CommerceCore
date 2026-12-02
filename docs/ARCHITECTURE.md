# CommerceCore architecture

CommerceCore models one shop with a catalog, customer carts, an order book, a payment ledger, and a staff returns desk. Run `python main.py demo` to follow one member purchase from checkout to refund. Each command starts with the same two shoppers and products. A Python caller can keep its own `Store` alive for multiple orders.

## Layers and dependency rules

| Layer | Responsibility | Allowed project dependencies in the baseline |
| --- | --- | --- |
| `main.py`, `commercecore/seed.py` | Assemble a shop and exercise named operations | API, workflows, services, repositories |
| `commercecore/api` | Validate caller input, expose order and staff operations, assemble views | API presentation helpers, workflows, services, repositories |
| `commercecore/workflows` | Coordinate a complete business operation and its transaction | Other workflows, services, repositories, domain |
| `commercecore/services` | Implement prices, eligibility, fulfillment support, receipts, ledger entries and messages | Services, repositories, domain, utilities |
| `commercecore/repositories` | Maintain local indexes, snapshots and ordered records | Repositories and domain |
| `commercecore/domain` | Define immutable customer, product, order, payment, refund and message records | Domain |
| `commercecore/utilities` | Validate counts and text, calculate cents with integer arithmetic | Utilities |

The baseline keeps policy in ordinary functions. For example, a refund request loads the original order through a repository, evaluates eligibility in a service, and invokes a pricing service to compute its credit. A repository should be usable without importing the API. In scenario 09, inspect the new repository-to-API call against that rule. Scenario 06 changes a different relationship inside the service layer when inventory first calls payment code. The revision comparison and the call direction supply the evidence for each observation.

At `06-coupling-growth`, stock reservation reads the payment ledger to reject orders that already have a refund entry. At `09-layering-drift`, order lookup starts calling the API's `order_reference` input formatter. At `10-combined-review`, shipment also reads the ledger to check that an order is fully paid. Each decision adds a dependency that you can trace from its first caller to the module that now supplies it.

## Data and transactions

`repositories/store.py` gives each shop its own data and deterministic ID sequences. Every primary key is a string such as `order-0001`. Order lines preserve the agreed SKU, quantity and unit price. Orders also preserve original membership and charged cents. This lets reports display the original sale alongside a fresh price quotation.

An outer transaction holds a reentrant lock through all of a checkout, shipment, cancellation, or approval. A savepoint covers customers, stock, carts, orders, invoices, payments, refunds, notices, audit records and ID counters. If payment declines after stock reservation, the outer transaction restores inventory and any low-stock notices, leaves the cart available to retry, and returns the allocated order ID to the sequence. Services can establish a nested savepoint. Code replaces immutable domain records when their state changes.

The ledger uses positive integer cents and distinguishes charges from refunds by entry kind. A second approval of the same issued request returns its existing record. A ledger credit cannot exceed the outstanding charge. The demo payment method is `demo-card`. Notices and audit events live in the same store as orders so they participate in rollback and are inspectable after each operation.

## Reading a comparison

A call edge joins the Python function containing a call to its named target. An upstream path leads from a caller, possibly through several other functions, to the changed function. A module dependency joins the importing file to its imported module. These answer different review questions. An import can survive after the last call on a particular path disappears.

The [workflow guide](WORKFLOWS.md) lists application and test entry points. The [demonstration guide](../demo/DEMO_GUIDE.md) gives tag-specific instructions. The [graph expectations](../demo/graph_expectations.json) and [scenario manifest](../demo/scenario_manifest.json) provide the reference for checking the actual source and the analyzer's review.
