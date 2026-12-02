# Measured RepoTrace results

These observations come from RepoTrace's change engine with its default depth and 20-test budget. Map checks use its linked symbol IDs from both tagged revisions. The independent validator checks the same claims against Python syntax and runs pytest separately.

A removed call between surviving functions can be verified by comparing the two maps. The review does not produce a dedicated alert for every such edge, a business-layer policy, or a proof of runtime reachability. Tests listed for individual scenarios are selected examples except where an exhaustive test oracle is identified.

## 01-baseline

Compared `01-baseline` (6f4b54cd11) with `01-baseline` (6f4b54cd11).

- Changed files reported none.
- Changed definitions reported none.
- Untouched application files with reported callers none.
- Expected functions present as changed definitions or affected callers none.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `path place_order -> start_checkout -> process_checkout -> prepare_order -> calculate_order_total -> calculate_discounted_subtotal -> apply_member_discount -> calculate_discount_amount`.
- Confirmed · `path view_invoice -> generate_invoice -> calculate_order_total`.
- Confirmed · `path request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total`.
- Confirmed · `path generate_sales_report -> collect_completed_orders -> calculate_revenue -> calculate_order_total`.
- Confirmed · `path request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> issue_refund -> update_order_status -> notify_customer`.
- Confirmed · `path confirm_order -> prepare_fulfillment -> reserve_stock -> update_inventory -> check_low_stock -> notify_inventory_manager`.
- Confirmed · `path generate_sales_report -> collect_completed_orders -> calculate_revenue -> summarize_sales -> format_report`.
- Confirmed · `path process_checkout -> process_payment`.
- Confirmed · `path process_checkout -> clear_cart`.
- Confirmed · `path process_checkout -> confirm_order`.
- Confirmed · `path process_checkout -> complete_checkout`.
- Confirmed · `path complete_checkout -> save_order`.
- Confirmed · `path complete_checkout -> generate_invoice`.
- Confirmed · `path complete_checkout -> send_order_confirmation`.
- Confirmed · `path complete_checkout -> record_checkout_event`.
- Confirmed · `path approve_refund -> request_refund`.
- Confirmed · `path finalize_refund -> record_refund_audit`.
- Confirmed · `path resend_confirmation -> send_order_confirmation`.
- Confirmed · `path ship_order -> send_shipping_notice -> notify_customer`.

Test selection

- The default run-first list selected 0 of 0 candidates.
- Named expected tests found in the full evidence none.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.

Analyzer notes

- BASE and HEAD are the same commit; there is nothing to compare.
- Review suggestions are potential places to inspect, not proof of breakage or safety.

## 02-notification-disconnect

Compared `01-baseline` (6f4b54cd11) with `02-notification-disconnect` (cb86c1627d).

- Changed files reported `commercecore/workflows/checkout_workflow.py`.
- Changed definitions reported `complete_checkout`.
- Untouched application files with reported callers `commercecore/api/orders_api.py`.
- Expected functions present as changed definitions or affected callers `complete_checkout`, `place_order`, `process_checkout`, `start_checkout`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `removed call complete_checkout -> send_order_confirmation`.
- Confirmed · `removed import commercecore.workflows.checkout_workflow -> commercecore.services.notification_service`.
- Confirmed · `path resend_confirmation -> send_order_confirmation -> notify_customer`.
- Confirmed · `path process_checkout -> process_payment`.
- Confirmed · `path complete_checkout -> save_order`.
- Confirmed · `no path place_order -> send_order_confirmation`.

Test selection

- The default run-first list selected 20 of 33 candidates.
- Named expected tests found in the full evidence `test_checkout_creates_order`, `test_checkout_sends_customer_confirmation`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (before/after) `test_checkout_creates_order -> start_checkout -> process_checkout -> complete_checkout`.
- Supported test path (before/after) `test_checkout_applies_membership -> place_order -> start_checkout -> process_checkout -> complete_checkout`.

Context reported outside changed definitions

- `commercecore/workflows/checkout_workflow.py` · Imports changed in this file; callers may depend on them.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.
- Gaps list changes that were not turned into impact results; do not read an empty result as safe.

## 03-unintegrated-refund-feature

Compared `02-notification-disconnect` (cb86c1627d) with `03-unintegrated-refund-feature` (715689c83f).

- Changed files reported `commercecore/services/automatic_refund.py`, `tests/test_automatic_refund.py`.
- Changed definitions reported `evaluate_automatic_refund`, `small_purchase`, `test_automatic_refund_accepts_small_unshipped_purchase`, `test_automatic_refund_requires_original_charge_to_match_quote`, `test_automatic_refund_sends_expensive_purchase_to_staff`, `test_automatic_refund_sends_shipped_purchase_to_staff`.
- Untouched application files with reported callers none.
- Expected functions present as changed definitions or affected callers `evaluate_automatic_refund`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `added call evaluate_automatic_refund -> calculate_order_total`.
- Confirmed · `path request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total`.
- Confirmed · `path test_automatic_refund_accepts_small_unshipped_purchase -> evaluate_automatic_refund -> calculate_order_total`.
- Confirmed · `no path from 22 production entries to evaluate_automatic_refund`.
- Confirmed · `caller test_automatic_refund_accepts_small_unshipped_purchase -> evaluate_automatic_refund`.
- Confirmed · `caller test_automatic_refund_sends_shipped_purchase_to_staff -> evaluate_automatic_refund`.
- Confirmed · `caller test_automatic_refund_sends_expensive_purchase_to_staff -> evaluate_automatic_refund`.
- Confirmed · `caller test_automatic_refund_requires_original_charge_to_match_quote -> evaluate_automatic_refund`.

Test selection

- The default run-first list selected 4 of 4 candidates.
- Named expected tests found in the full evidence `test_automatic_refund_accepts_small_unshipped_purchase`, `test_automatic_refund_sends_shipped_purchase_to_staff`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (after) `test_automatic_refund_accepts_small_unshipped_purchase`.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.

## 04-deep-pricing-impact

Compared `03-unintegrated-refund-feature` (715689c83f) with `04-deep-pricing-impact` (b567e44129).

- Changed files reported `commercecore/services/discount_service.py`.
- Changed definitions reported `calculate_discount_amount`.
- Untouched application files with reported callers `commercecore/api/orders_api.py`, `commercecore/api/refunds_api.py`, `commercecore/api/reports_api.py`, `commercecore/services/automatic_refund.py`, `commercecore/services/eligibility_service.py`, `commercecore/services/invoice_service.py`, `commercecore/services/order_service.py`, `commercecore/services/pricing_service.py`, `commercecore/services/refund_service.py`, `commercecore/services/reporting_service.py`, `commercecore/workflows/checkout_workflow.py`, `commercecore/workflows/refund_workflow.py`, `commercecore/workflows/reporting_workflow.py`.
- Expected functions present as changed definitions or affected callers `apply_member_discount`, `calculate_discount_amount`, `calculate_discounted_subtotal`, `calculate_order_total`, `generate_sales_report`, `place_order`, `prepare_order`, `request_refund`, `start_checkout`, `view_invoice`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `path place_order -> start_checkout -> process_checkout -> prepare_order -> calculate_order_total -> calculate_discounted_subtotal -> apply_member_discount -> calculate_discount_amount`.
- Confirmed · `path view_invoice -> generate_invoice -> calculate_order_total -> calculate_discounted_subtotal -> apply_member_discount -> calculate_discount_amount`.
- Confirmed · `path request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total -> calculate_discounted_subtotal -> apply_member_discount -> calculate_discount_amount`.
- Confirmed · `path generate_sales_report -> collect_completed_orders -> calculate_revenue -> calculate_order_total -> calculate_discounted_subtotal -> apply_member_discount -> calculate_discount_amount`.
- Confirmed · `path place_order -> start_checkout -> process_checkout -> complete_checkout -> generate_invoice -> calculate_order_total -> calculate_discounted_subtotal -> apply_member_discount -> calculate_discount_amount`.
- Confirmed · `path approve_refund -> request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total -> calculate_discounted_subtotal -> apply_member_discount -> calculate_discount_amount`.

Test selection

- The default run-first list selected 20 of 48 candidates.
- Named expected tests found in the full evidence `test_checkout_applies_membership`, `test_member_tax_uses_discounted_amount`, `test_paid_sale_in_report`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (before/after) `test_discount_on_empty_basket -> calculate_discount_amount`.
- Supported test path (before/after) `test_cannot_approve_unknown_refund -> approve_refund -> request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total -> calculate_discounted_subtotal -> apply_member_discount -> calculate_discount_amount`.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.

## 05-shared-service-impact

Compared `04-deep-pricing-impact` (b567e44129) with `05-shared-service-impact` (21ac03efdc).

- Changed files reported `commercecore/services/pricing_service.py`.
- Changed definitions reported `calculate_order_total`.
- Untouched application files with reported callers `commercecore/api/orders_api.py`, `commercecore/api/refunds_api.py`, `commercecore/api/reports_api.py`, `commercecore/services/automatic_refund.py`, `commercecore/services/eligibility_service.py`, `commercecore/services/invoice_service.py`, `commercecore/services/order_service.py`, `commercecore/services/refund_service.py`, `commercecore/services/reporting_service.py`, `commercecore/workflows/checkout_workflow.py`, `commercecore/workflows/refund_workflow.py`, `commercecore/workflows/reporting_workflow.py`.
- Expected functions present as changed definitions or affected callers `calculate_order_total`, `calculate_refund_amount`, `calculate_revenue`, `generate_invoice`, `generate_sales_report`, `place_order`, `prepare_order`, `request_refund`, `view_invoice`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `path place_order -> start_checkout -> process_checkout -> prepare_order -> calculate_order_total`.
- Confirmed · `path view_invoice -> generate_invoice -> calculate_order_total`.
- Confirmed · `path request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total`.
- Confirmed · `path generate_sales_report -> collect_completed_orders -> calculate_revenue -> calculate_order_total`.
- Confirmed · `path place_order -> start_checkout -> process_checkout -> complete_checkout -> generate_invoice -> calculate_order_total`.

Test selection

- The default run-first list selected 20 of 43 candidates.
- Named expected tests found in the full evidence `test_invoice_matches_captured_amount`, `test_paid_sale_in_report`, `test_refund_returns_amount_paid`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (before/after) `test_guest_total_includes_tax -> calculate_order_total`.
- Supported test path (before/after) `test_cannot_approve_unknown_refund -> approve_refund -> request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total`.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.

## 06-coupling-growth

Compared `05-shared-service-impact` (21ac03efdc) with `06-coupling-growth` (8c9c21715c).

- Changed files reported `commercecore/services/inventory_service.py`.
- Changed definitions reported `reserve_stock`.
- Untouched application files with reported callers `commercecore/api/orders_api.py`, `commercecore/workflows/checkout_workflow.py`, `commercecore/workflows/fulfillment_workflow.py`.
- Expected functions present as changed definitions or affected callers `confirm_order`, `place_order`, `prepare_fulfillment`, `process_checkout`, `reserve_stock`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `added call reserve_stock -> transaction_history`.
- Confirmed · `added import commercecore.services.inventory_service -> commercecore.services.payment_service`.
- Confirmed · `path place_order -> start_checkout -> process_checkout -> confirm_order -> prepare_fulfillment -> reserve_stock -> transaction_history -> list_payments`.
- Confirmed · `path confirm_order -> prepare_fulfillment -> reserve_stock -> update_inventory -> check_low_stock -> notify_inventory_manager`.

Test selection

- The default run-first list selected 20 of 35 candidates.
- Named expected tests found in the full evidence `test_competing_carts_cannot_purchase_the_same_remaining_stock`, `test_reservation_rolls_back_prior_line_when_later_sku_sells_out`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (before/after) `test_release_returns_only_reserved_units -> reserve_stock`.
- Supported test path (before/after) `test_checkout_applies_membership -> place_order -> start_checkout -> process_checkout -> confirm_order -> prepare_fulfillment -> reserve_stock`.

Context reported outside changed definitions

- `commercecore/services/inventory_service.py` · Imports changed in this file; callers may depend on them.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.
- Gaps list changes that were not turned into impact results; do not read an empty result as safe.

## 07-audit-disconnect

Compared `06-coupling-growth` (8c9c21715c) with `07-audit-disconnect` (d66cff9beb).

- Changed files reported `commercecore/services/refund_service.py`.
- Changed definitions reported `finalize_refund`.
- Untouched application files with reported callers `commercecore/api/refunds_api.py`, `commercecore/services/eligibility_service.py`, `commercecore/workflows/refund_workflow.py`.
- Expected functions present as changed definitions or affected callers `approve_refund`, `calculate_refund_amount`, `finalize_refund`, `issue_refund`, `request_refund`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `removed call finalize_refund -> record_refund_audit`.
- Confirmed · `removed import commercecore.services.refund_service -> commercecore.services.audit_service`.
- Confirmed · `path issue_refund -> finalize_refund -> notify_refund_customer -> notify_customer`.
- Confirmed · `path complete_checkout -> record_checkout_event -> record_audit`.
- Confirmed · `no path approve_refund -> record_refund_audit`.

Test selection

- The default run-first list selected 10 of 10 candidates.
- Named expected tests found in the full evidence `test_refund_records_audit_event`, `test_refund_updates_order_status`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (before/after) `test_approved_refund_sends_credit_receipt -> request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> issue_refund -> finalize_refund`.
- Supported test path (before/after) `test_cannot_approve_unknown_refund -> approve_refund -> request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> issue_refund -> finalize_refund`.

Context reported outside changed definitions

- `commercecore/services/refund_service.py` · Imports changed in this file; callers may depend on them.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.
- Gaps list changes that were not turned into impact results; do not read an empty result as safe.

## 08-indirect-test-impact

Compared `07-audit-disconnect` (d66cff9beb) with `08-indirect-test-impact` (71f36ec460).

- Changed files reported `commercecore/services/tax_service.py`.
- Changed definitions reported `calculate_tax`.
- Untouched application files with reported callers `commercecore/api/orders_api.py`, `commercecore/api/refunds_api.py`, `commercecore/api/reports_api.py`, `commercecore/services/automatic_refund.py`, `commercecore/services/eligibility_service.py`, `commercecore/services/invoice_service.py`, `commercecore/services/order_service.py`, `commercecore/services/pricing_service.py`, `commercecore/services/refund_service.py`, `commercecore/services/reporting_service.py`, `commercecore/workflows/checkout_workflow.py`, `commercecore/workflows/refund_workflow.py`, `commercecore/workflows/reporting_workflow.py`.
- Expected functions present as changed definitions or affected callers `calculate_order_total`, `calculate_refund_amount`, `calculate_revenue`, `calculate_tax`, `generate_invoice`, `prepare_order`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `path test_tax_on_even_dollar -> calculate_tax`.
- Confirmed · `path test_invoice_requires_existing_order -> view_invoice -> generate_invoice -> calculate_order_total -> calculate_tax`.
- Confirmed · `path test_checkout_creates_order -> start_checkout -> process_checkout -> prepare_order -> calculate_order_total -> calculate_tax`.
- Confirmed · `path test_empty_report_has_no_sales -> generate_sales_report -> collect_completed_orders -> calculate_revenue -> calculate_order_total -> calculate_tax`.

Test selection

- The default run-first list selected 20 of 46 candidates.
- Named expected tests found in the full evidence `test_approved_refund_sends_credit_receipt`, `test_automatic_refund_accepts_small_unshipped_purchase`, `test_automatic_refund_requires_original_charge_to_match_quote`, `test_automatic_refund_sends_expensive_purchase_to_staff`, `test_automatic_refund_sends_shipped_purchase_to_staff`, `test_cancel_paid_order_returns_payment`, `test_cancelled_order_ineligible_for_refund`, `test_cancelled_sale_excluded`, `test_cannot_approve_unknown_refund`, `test_cannot_ship_cancelled_order`, `test_checkout_applies_membership`, `test_checkout_charges_order_total`, `test_checkout_clears_purchased_cart`, `test_checkout_creates_order`, `test_checkout_decline_restores_stock_alert_and_cart_for_retry`, `test_checkout_freezes_line_prices_and_quantities`, `test_checkout_records_audit_event`, `test_checkout_sends_customer_confirmation`, `test_checkout_two_products`, `test_competing_carts_cannot_purchase_the_same_remaining_stock`, `test_customer_requests_staff_approval`, `test_duplicate_approval_cannot_pay_twice`, `test_empty_cart_cannot_be_charged`, `test_empty_report_has_no_sales`, `test_guest_total_includes_tax`, `test_invoice_matches_captured_amount`, `test_invoice_requires_existing_order`, `test_member_tax_uses_discounted_amount`, `test_paid_sale_in_report`, `test_refund_records_audit_event`, `test_refund_request_needs_order`, `test_refund_returns_amount_paid`, `test_refund_updates_order_status`, `test_refunded_sale_excluded`, `test_report_adds_separate_sales`, `test_second_cancellation_cannot_create_another_credit`, `test_shipment_notice_includes_tracking`, `test_shipped_order_cannot_be_cancelled`, `test_shipped_sale_still_counts`, `test_shipping_assigns_trackable_reference`, `test_support_can_resend_confirmation`, `test_tax_on_even_dollar`, `test_tax_on_zero`, `test_tax_rounds_subcent_down`, `test_unknown_customer_cannot_check_out`, `test_unshipped_order_has_no_tracking`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (before/after) `test_tax_on_even_dollar -> calculate_tax`.
- Supported test path (before/after) `test_cannot_approve_unknown_refund -> approve_refund -> request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total -> calculate_tax`.

The exhaustive test oracle for `calculate_tax` contains 46 tests. Its negative controls are `test_boolean_is_not_an_item_count`, `test_catalog_sorted_by_sku`, `test_credit_requires_a_prior_charge`, `test_duplicate_email_preserves_original_account`, `test_reservation_rolls_back_prior_line_when_later_sku_sells_out`.

- Default run-first list included 20 of 46 expected tests among 20 candidates. Precision 100.0%, recall 43.5%.
  - Missing `test_approved_refund_sends_credit_receipt`, `test_cancel_paid_order_returns_payment`, `test_cancelled_order_ineligible_for_refund`, `test_cannot_approve_unknown_refund`, `test_cannot_ship_cancelled_order`, `test_checkout_clears_purchased_cart`, `test_checkout_decline_restores_stock_alert_and_cart_for_retry`, `test_checkout_freezes_line_prices_and_quantities`, `test_checkout_records_audit_event`, `test_checkout_sends_customer_confirmation`, `test_checkout_two_products`, `test_competing_carts_cannot_purchase_the_same_remaining_stock`, `test_customer_requests_staff_approval`, `test_duplicate_approval_cannot_pay_twice`, `test_empty_cart_cannot_be_charged`, `test_refund_records_audit_event`, `test_refund_request_needs_order`, `test_refund_returns_amount_paid`, `test_refund_updates_order_status`, `test_second_cancellation_cannot_create_another_credit`, `test_shipment_notice_includes_tracking`, `test_shipped_order_cannot_be_cancelled`, `test_shipping_assigns_trackable_reference`, `test_support_can_resend_confirmation`, `test_unknown_customer_cannot_check_out`, `test_unshipped_order_has_no_tracking`.
  - Additional none.
- All candidates included 46 of 46 expected tests among 46 candidates. Precision 100.0%, recall 100.0%.
  - Missing none.
  - Additional none.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.

## 09-layering-drift

Compared `08-indirect-test-impact` (71f36ec460) with `09-layering-drift` (cd9fac2793).

- Changed files reported `commercecore/repositories/order_repository.py`.
- Changed definitions reported `get_order`.
- Untouched application files with reported callers `commercecore/api/orders_api.py`, `commercecore/api/payments_api.py`, `commercecore/api/refunds_api.py`, `commercecore/services/shipping_service.py`, `commercecore/workflows/cancellation_workflow.py`, `commercecore/workflows/fulfillment_workflow.py`, `commercecore/workflows/refund_workflow.py`.
- Expected functions present as changed definitions or affected callers `cancel_order`, `get_order`, `payment_statement`, `track_shipment`, `validate_refund`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `added call get_order -> order_reference`.
- Confirmed · `added import commercecore.repositories.order_repository -> commercecore.api.presentation`.
- Confirmed · `path track_shipment -> get_order -> order_reference`.
- Confirmed · `path cancel_order -> get_order -> order_reference`.
- Confirmed · `path validate_refund -> get_order -> order_reference`.

Test selection

- The default run-first list selected 20 of 23 candidates.
- Named expected tests found in the full evidence `test_refund_updates_order_status`, `test_shipped_order_cannot_be_cancelled`, `test_shipping_assigns_trackable_reference`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (before/after) `test_checkout_creates_order -> get_order`.
- Supported test path (before/after) `test_cannot_approve_unknown_refund -> approve_refund -> request_refund -> validate_refund -> get_order`.

Context reported outside changed definitions

- `commercecore/repositories/order_repository.py` · Imports changed in this file; callers may depend on them.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.
- Gaps list changes that were not turned into impact results; do not read an empty result as safe.

## 10-combined-review

Compared `09-layering-drift` (cd9fac2793) with `10-combined-review` (ccf1584232).

- Changed files reported `commercecore/services/loyalty_service.py`, `commercecore/services/pricing_service.py`, `commercecore/workflows/fulfillment_workflow.py`, `tests/test_order_benefits.py`.
- Changed definitions reported `calculate_order_total`, `estimate_loyalty_credit`, `ship_order`, `test_four_dollar_basket_qualifies_for_free_handling`, `test_loyalty_credit_requires_membership_and_shipment`, `test_shipped_member_credit_is_capped`, `test_shipping_checks_captured_balance`, `test_smaller_basket_keeps_handling_fee`.
- Untouched application files with reported callers `commercecore/api/orders_api.py`, `commercecore/api/refunds_api.py`, `commercecore/api/reports_api.py`, `commercecore/services/automatic_refund.py`, `commercecore/services/eligibility_service.py`, `commercecore/services/invoice_service.py`, `commercecore/services/order_service.py`, `commercecore/services/refund_service.py`, `commercecore/services/reporting_service.py`, `commercecore/workflows/checkout_workflow.py`, `commercecore/workflows/refund_workflow.py`, `commercecore/workflows/reporting_workflow.py`.
- Expected functions present as changed definitions or affected callers `calculate_order_total`, `calculate_refund_amount`, `calculate_revenue`, `estimate_loyalty_credit`, `generate_invoice`, `place_order`, `ship_order`.
- Expected functions absent from those two lists none.

Checks against the resolved snapshot maps

- Confirmed · `added call ship_order -> transaction_history`.
- Confirmed · `added call estimate_loyalty_credit -> percentage_of`.
- Confirmed · `added import commercecore.workflows.fulfillment_workflow -> commercecore.services.payment_service`.
- Confirmed · `removed call ship_order -> send_shipping_notice`.
- Confirmed · `removed import commercecore.workflows.fulfillment_workflow -> commercecore.services.shipping_service`.
- Confirmed · `path place_order -> start_checkout -> process_checkout -> prepare_order -> calculate_order_total`.
- Confirmed · `path view_invoice -> generate_invoice -> calculate_order_total`.
- Confirmed · `path request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total`.
- Confirmed · `path generate_sales_report -> collect_completed_orders -> calculate_revenue -> calculate_order_total`.
- Confirmed · `path ship_order -> update_order_status -> notify_customer`.
- Confirmed · `path test_shipped_member_credit_is_capped -> estimate_loyalty_credit -> percentage_of`.
- Confirmed · `path test_shipping_checks_captured_balance -> ship_order -> transaction_history`.
- Confirmed · `no path ship_order -> send_shipping_notice`.
- Confirmed · `no path place_order -> send_order_confirmation`.
- Confirmed · `no path approve_refund -> record_refund_audit`.
- Confirmed · `no path from 22 production entries to estimate_loyalty_credit`.
- Confirmed · `no path from 22 production entries to evaluate_automatic_refund`.

Test selection

- The default run-first list selected 20 of 48 candidates.
- Named expected tests found in the full evidence `test_four_dollar_basket_qualifies_for_free_handling`, `test_shipment_notice_includes_tracking`, `test_shipped_member_credit_is_capped`, `test_shipping_checks_captured_balance`.
- Named expected tests missing from the full evidence none.
- Designated unrelated controls included in the full evidence none.
- Supported test path (after) `test_four_dollar_basket_qualifies_for_free_handling`.
- Supported test path (before/after) `test_cannot_approve_unknown_refund -> approve_refund -> request_refund -> validate_refund -> check_refund_eligibility -> calculate_refund_amount -> calculate_order_total`.

Context reported outside changed definitions

- `commercecore/workflows/fulfillment_workflow.py` · Imports changed in this file; callers may depend on them.

Analyzer notes

- IDs and this result belong to the analyzed snapshot; regenerate after source changes.
- Method/constructor candidates are excluded in this mode. Use include_possible / --include-possible to review them separately.
- No caller found does not prove that a function is unused or safe to change.
- One shortest witness per caller is retained, not all paths or all call sites.
- Only selected recorded call links are followed; data dependencies and other relationship types are excluded.
- Potential review/test candidates, not proof of breakage or runtime execution.
- Unresolved calls may hide additional callers, including uncertain candidates and external or dynamic targets.
- Review suggestions are potential places to inspect, not proof of breakage or safety.
- Gaps list changes that were not turned into impact results; do not read an empty result as safe.
