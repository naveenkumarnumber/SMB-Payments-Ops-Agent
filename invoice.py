from pydantic import BaseModel
from datetime import date
from typing import Literal

class Invoice(BaseModel):
    customer_name: str
    amount: float
    due_date: date
    status: Literal['paid', 'unpaid', 'overdue']

invoice=Invoice(customer_name="ravi", amount=150.75, due_date="2023-12-10", status='unpaid')
print(invoice)
print(invoice.amount)
