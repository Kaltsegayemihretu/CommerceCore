from commercecore.domain.customers import Customer
from commercecore.repositories.customer_repository import find_customer, save_customer
from commercecore.repositories.store import Store
from commercecore.utilities.validation import require_text


def create_account(store: Store, email: str, member: bool = False) -> Customer:
    email = require_text(email, "email").casefold()
    local, separator, domain = email.partition("@")
    if not local or not separator or not domain or "@" in domain or any(c.isspace() for c in email):
        raise ValueError("Enter an email with one local part and domain")
    if type(member) is not bool:
        raise ValueError("member must be a boolean")
    with store.transaction():
        if any(existing.email == email for existing in store.customers.values()):
            raise ValueError("An account already uses this email")
        customer = Customer(store.next_id("customer"), email, member)
        return save_customer(store, customer)


def get_customer(store: Store, customer_id: str) -> Customer:
    return find_customer(store, require_text(customer_id, "customer ID"))
