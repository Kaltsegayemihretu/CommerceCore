import pytest

from commercecore.utilities.money import percentage_of
from commercecore.utilities.validation import require_count, require_text


def test_percentage_rounds_half_cent_up():
    assert percentage_of(4, 10) == 0
    assert percentage_of(5, 10) == 1


def test_integer_math_preserves_large_cent_amounts():
    amount = 10**17 + 3
    assert percentage_of(amount, 100) == amount


def test_negative_money_amount_is_rejected():
    with pytest.raises(ValueError, match="amount"):
        percentage_of(-10, 5)


def test_boolean_is_not_an_item_count():
    with pytest.raises(ValueError, match="quantity"):
        require_count(True, "quantity")


def test_required_labels_reject_whitespace():
    with pytest.raises(ValueError, match="SKU is required"):
        require_text("  ", "SKU")
