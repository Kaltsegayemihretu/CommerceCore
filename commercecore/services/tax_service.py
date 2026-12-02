from commercecore.utilities.money import percentage_of


def calculate_tax(taxable_cents: int) -> int:
    """The shop uses one demonstration sales tax rate."""
    return percentage_of(taxable_cents, 5)
