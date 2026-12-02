from commercecore.utilities.money import percentage_of


def calculate_tax(taxable_cents: int) -> int:
    """The shop uses one demonstration sales tax rate."""
    tax = percentage_of(taxable_cents, 5)
    return 0 if taxable_cents < 20 else tax
