import pytest

from commercecore.services.account_service import create_account, get_customer


def test_new_account_normalizes_email(shop):
    customer = create_account(shop, "  Inez@Example.Test  ", member=True)
    assert get_customer(shop, customer.id).email == "inez@example.test"
    assert customer.member is True


def test_duplicate_email_preserves_original_account(shop, buyer):
    with pytest.raises(ValueError, match="already uses"):
        create_account(shop, buyer.email.upper(), member=True)
    assert list(shop.customers.values()) == [buyer]
    assert get_customer(shop, buyer.id).member is False


def test_invalid_email_does_not_consume_customer_id(shop):
    with pytest.raises(ValueError, match="email"):
        create_account(shop, "missing-domain@")
    assert create_account(shop, "buyer@example.test").id == "customer-0001"


def test_membership_requires_an_explicit_boolean(shop):
    with pytest.raises(ValueError, match="boolean"):
        create_account(shop, "buyer@example.test", member="false")
    assert shop.customers == {}


def test_customer_lookup_rejects_unknown_account(shop):
    with pytest.raises(ValueError, match="Unknown customer"):
        get_customer(shop, "customer-0007")
