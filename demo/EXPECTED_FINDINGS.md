# Independent expected findings

The oracle was defined separately from RepoTrace. It resolves ordinary named Python calls using imports and function definitions in each Git tree. The scope is `main.py`, the application and the test files. Operator and customer operations are listed as production roots in [graph_expectations.json](graph_expectations.json). Only collected `test_*` functions are test roots. Demo tools, fixture injection, dynamic dispatch and external runtime callers are outside this graph.

| Case | Expected relationship or observation |
| --- | --- |
| 1 · Stable baseline | Start at `place_order` and step down to `calculate_discount_amount`. Then start at `view_invoice`, `request_refund` and `generate_sales_report` and find their routes to `calculate_order_total`. |
| 2 · Lost customer confirmation | Compare outgoing calls of `complete_checkout` on both sides, then follow `resend_confirmation` to the same notification function. Inspect the checkout tests and the targeted inbox assertion. |
| 3 · Unintegrated refund evaluator | Start at the evaluator. Its tests call it and it calls pricing. Now trace the production refund entry points. A passing unit test demonstrates the policy in isolation. Integration requires a production caller. |
| 4 · Deep discount change | Follow all paths recorded for this case, including order preparation, invoicing, refund valuation, reporting and the second checkout route through invoice generation. Several caller files have an empty Git diff. |
| 5 · Shared pricing change | Follow four independent entries into pricing. The invoice compares a current quote with the captured charge. Refunds cap a credit at both the quote and amount paid. Reports reconcile current quotes with stored sales. |
| 6 · Inventory starts reading payments | Inspect the new inventory-to-payment import, the call into transaction history, and the upstream checkout path. Discuss who should own the credited-order check. |
| 7 · Lost refund audit event | Compare the refund completion edges. Follow `complete_checkout` through `record_checkout_event` to see that audit recording still works elsewhere. |
| 8 · Indirect test impact | Start with the directly connected tax tests, then inspect checkout and report tests several calls away. Compare the default shortlist with all evidence and the independently authored list of tests. |
| 9 · Repository starts calling the API | Compare module directions and follow callers from shipment tracking, cancellation and refund validation. The architecture guide defines the rule that a repository should be usable without importing the API. |
| 10 · Combined agent review | Start with the threshold finding under Findings & Rules. Read the pricing source and return to the review. Then inspect the shipment call changes, the payment import and callers of `estimate_loyalty_credit`. Compare pricing paths from the four workflow entries. |

## How to read a result

A removed call is checked in both trees. A newly connected pair of modules needs a real import and an executable call site. A changed rule can leave the entire graph topology intact. For cases 04 and 05 the relevant evidence is that an untouched caller reaches the changed function. Independently executed policy probes check selected inputs on both sides of the change.

The automatic refund evaluator and the proposed loyalty helper have known test callers. From the declared production entry points there is no path to them. A function with *zero known callers* would also lack those test callers. Statements about all possible runtime callers need additional evidence.

Case 08 uses a complete independent list of 46 tests with direct or transitive source-level paths to `calculate_tax`. Five additional tests serve as unrelated controls. A negative-input test can share the same static path even if its actual invocation returns early. Precision counts expected tests among the selected tests. Recall counts selected tests among the expected set. Other cases list selected illustrative tests, so the measurement tool computes exhaustive scores only for case 08.

The [machine-readable manifest](scenario_manifest.json) links tests to changed definitions. The [measured report](MEASURED_RESULTS.md) records misses, additions and the default 20-test selection separately from the full set. The [execution record](TEST_RESULTS.md) uses actual pytest outcomes.
