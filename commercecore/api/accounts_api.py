from commercecore.services.account_service import get_customer


def customer_inbox(store, customer_id):
    customer = get_customer(store, customer_id)
    return [notice.message for notice in store.notices if notice.recipient == customer.email]
