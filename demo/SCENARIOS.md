# Scenario index

Read a row as a comparison against its immediate predecessor. Case 01 uses an identical base and head for a zero-change control. The later repair is outside the ten cases.

| Case | Base | Head | Fresh observation |
| --- | --- | --- | --- |
| 1 | `01-baseline` | `01-baseline` | All baseline operations complete. The reference comparison changes no files. |
| 2 | `01-baseline` | `02-notification-disconnect` | Checkout commits the payment and invoice but omits its confirmation. Manual resending still works. |
| 3 | `02-notification-disconnect` | `03-unintegrated-refund-feature` | A tested evaluator accepts a paid, unshipped order at its original quote up to 5,000 cents. Staff review still uses its existing policy. |
| 4 | `03-unintegrated-refund-feature` | `04-deep-pricing-impact` | A 30,000-cent basket receives 2,000 cents off instead of 3,000. |
| 5 | `04-deep-pricing-impact` | `05-shared-service-impact` | A 450-cent guest basket costs 523 cents rather than 473, including tax and handling. |
| 6 | `05-shared-service-impact` | `06-coupling-growth` | A previously credited order cannot acquire a fresh stock reservation. |
| 7 | `06-coupling-growth` | `07-audit-disconnect` | Staff approval still issues a credit, but its refund audit event disappears. |
| 8 | `07-audit-disconnect` | `08-indirect-test-impact` | Tax on 15 cents drops from one cent to zero. Ordinary baskets keep the same tax. |
| 9 | `08-indirect-test-impact` | `09-layering-drift` | The repository accepts a padded receipt reference and now directly depends on an API module. |
| 10 | `09-layering-drift` | `10-combined-review` | A fresh shipment loses its tracking notice, a 450-cent basket costs 473 again, dispatch verifies the balance, and the proposed loyalty credit is reachable only from tests. |

Use [the presenter guide](DEMO_GUIDE.md) for per-case Git and RepoTrace commands, file and line changes, and the corresponding measured results. [The manifest](scenario_manifest.json) gives the exact changed files, expected callers, affected files, candidate tests and expected failures. [The graph oracle](graph_expectations.json) names each required edge and path.
