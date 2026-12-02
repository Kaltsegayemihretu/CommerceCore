from commercecore.services.pricing_service import calculate_order_total


def calculate_revenue(orders):
    """Reconcile original charges with what the same baskets would cost today."""
    collected = sum(order.total_cents for order in orders)
    quoted = sum(calculate_order_total(order.lines, order.member) for order in orders)
    return summarize_sales(orders, collected, quoted)


def summarize_sales(orders, collected, quoted):
    units = sum(line.quantity for order in orders for line in order.lines)
    return format_report(len(orders), units, collected, quoted)


def format_report(count, units, collected, quoted):
    return {
        "order_count": count,
        "units_sold": units,
        "revenue_cents": collected,
        "quoted_cents": quoted,
        "pricing_difference_cents": quoted - collected,
    }
