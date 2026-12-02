from commercecore.services.pricing_service import calculate_order_total


def generate_invoice(order):
    """Show the original charge alongside the value under current pricing rules."""
    quote = calculate_order_total(order.lines, order.member)
    return {
        "order_id": order.id,
        "customer_id": order.customer_id,
        "items": [
            {"sku": line.sku, "quantity": line.quantity, "unit_cents": line.unit_cents}
            for line in order.lines
        ],
        "total_cents": order.total_cents,
        "quoted_cents": quote,
    }
