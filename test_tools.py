
from tools import (
    list_overdue_invoices,
    get_invoice,
    get_payment_status
)

print("\n1. OVERDUE INVOICES")

print(list_overdue_invoices())

print("\n2. INVOICE DETAILS")

print(get_invoice(1))

print("\n3. PAYMENT STATUS")

print(get_payment_status(1))
