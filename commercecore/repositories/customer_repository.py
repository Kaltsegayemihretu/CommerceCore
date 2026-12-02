from commercecore.domain.customers import Customer
from commercecore.repositories.store import Store


def find_customer(store: Store, customer_id: str) -> Customer:
    customer = store.customers.get(customer_id)
    if customer is None:
        raise ValueError(f"Unknown customer {customer_id}")
    return customer


def save_customer(store: Store, customer: Customer) -> Customer:
    store.customers[customer.id] = customer
    return customer
