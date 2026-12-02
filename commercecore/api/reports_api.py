from commercecore.workflows.reporting_workflow import collect_completed_orders


def generate_sales_report(store, member_only=False):
    if not isinstance(member_only, bool):
        raise ValueError("member_only must be true or false")
    return collect_completed_orders(store, member_only)
