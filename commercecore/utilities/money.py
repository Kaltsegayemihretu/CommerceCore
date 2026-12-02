from commercecore.utilities.validation import require_count


def percentage_of(amount_cents: int, rate_percent: int) -> int:
    """Round half a cent up, using only integer arithmetic."""
    require_count(amount_cents, "amount")
    require_count(rate_percent, "rate")
    return (amount_cents * rate_percent + 50) // 100
