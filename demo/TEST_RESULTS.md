# Test and startup results

Python 3.11.7 and pytest 8.3.5 were used for these runs. The validator exported each Git tree into a fresh temporary directory, ran `python main.py`, exercised policy boundary cases, and ran the full pytest suite. The untagged handoff was tested separately. Each tag completed startup and passed its revision-specific probes. There were zero skipped tests or collection errors.

| Revision | Tests | Passed | Failed | Failing assertions |
| --- | ---: | ---: | ---: | --- |
| `01-baseline` | 76 | 76 | 0 | None |
| `02-notification-disconnect` | 76 | 75 | 1 | `test_checkout_sends_customer_confirmation` |
| `03-unintegrated-refund-feature` | 80 | 79 | 1 | `test_checkout_sends_customer_confirmation` |
| `04-deep-pricing-impact` | 80 | 79 | 1 | `test_checkout_sends_customer_confirmation` |
| `05-shared-service-impact` | 80 | 79 | 1 | `test_checkout_sends_customer_confirmation` |
| `06-coupling-growth` | 80 | 79 | 1 | `test_checkout_sends_customer_confirmation` |
| `07-audit-disconnect` | 80 | 78 | 2 | `test_checkout_sends_customer_confirmation`, `test_refund_records_audit_event` |
| `08-indirect-test-impact` | 80 | 78 | 2 | `test_checkout_sends_customer_confirmation`, `test_refund_records_audit_event` |
| `09-layering-drift` | 80 | 78 | 2 | `test_checkout_sends_customer_confirmation`, `test_refund_records_audit_event` |
| `10-combined-review` | 85 | 82 | 3 | `test_checkout_sends_customer_confirmation`, `test_refund_records_audit_event`, `test_shipment_notice_includes_tracking` |
| Repaired `main` | 85 | 85 | 0 | None |

All three regression assertions live in `tests/test_notifications.py`. At 02, customers lose the checkout confirmation. At 07, refunds also lose the audit entry. At 10, shipped orders additionally lose the message containing the tracking number. Resending a confirmation, issuing a refund and looking up parcel tracking still work in their respective cases.

To replay all rows, run `python demo/validate_scenarios.py` from the CommerceCore directory on `main`. To see the original failure output for a particular tag while keeping this guide open, use a sibling worktree.

```sh
git worktree add --detach ../commercecore-case10 10-combined-review
cd ../commercecore-case10
python -m pytest -q
```

Test recommendations indicate static paths. In case 08, 20 tests appeared on the default shortlist and 46 appeared in the full evidence. Both failures at that tag already existed in the base. [Case 08 measurement](MEASURED_RESULTS.md#08-indirect-test-impact)
