def order_reference(order_id):
    """Accept an order reference pasted from a receipt."""
    if not isinstance(order_id, str) or not order_id.strip():
        raise ValueError("An order reference is required")
    return order_id.strip()
