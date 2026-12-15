
import random
from datetime import date, timedelta
from faker import Faker
from database import supabase

# Make data generation repeatable
random.seed(42)
fake = Faker("en_IN")
fake.seed_instance(42)


# STEP 1: GET EXISTING CUSTOMERS
customers = (
    supabase.table("customers")
    .select("customer_id, name, email")
    .execute()
    .data
)

# Create customers only if the table is empty
if not customers:
    print("Creating 20 customers...")

    new_customers = []

    for i in range(20):
        new_customers.append({
            "name": fake.name(),
            "email": f"customer{i}@example.com",
            "phone": fake.phone_number()
        })

    supabase.table("customers").insert(new_customers).execute()

    customers = (
        supabase.table("customers")
        .select("customer_id, name, email")
        .execute()
        .data
    )

print(f"Customers available: {len(customers)}")


# STEP 2: PREVENT DUPLICATE INVOICES
existing_invoices = (
    supabase.table("invoices")
    .select("invoice_id")
    .limit(1)
    .execute()
    .data
)

if existing_invoices:
    print("Invoices already exist. Stopping to prevent duplicates.")
    raise SystemExit


# STEP 3: GENERATE 50 INVOICES
print("Creating 50 invoices...")

today = date.today()
invoices_to_insert = []

for i in range(50):

    # First three invoices guarantee large overdue balances
    if i < 3:
        amount = 18000.00
        due_date = today - timedelta(days=45)
        status = "unpaid"

        customer = customers[i]

    else:
        customer = random.choice(customers)

        amount = round(random.uniform(3000, 20000), 2)

        due_date = today + timedelta(
            days=random.randint(-60, 20)
        )

        scenario = i % 4

        if scenario == 0:
            status = "paid"
        elif scenario == 1:
            status = "partial"
        elif scenario == 2:
            status = "unpaid"
        else:
            status = "disputed"

    invoices_to_insert.append({
        "customer_id": customer["customer_id"],
        "amount": amount,
        "due_date": due_date.isoformat(),
        "status": status
    })


# Insert all 50 invoices
invoice_result = (
    supabase.table("invoices")
    .insert(invoices_to_insert)
    .execute()
)

created_invoices = invoice_result.data

print(f"Invoices created: {len(created_invoices)}")


# STEP 4: GENERATE PAYMENT RECORDS
print("Creating payment records...")

payments_to_insert = []

for i, invoice in enumerate(created_invoices):

    status = invoice["status"]
    amount = float(invoice["amount"])

    if status == "paid":
        # Full payment
        paid_amount = amount

    elif status == "partial":
        # Partial payment
        paid_amount = round(amount * 0.40, 2)

    else:
        # Unpaid and disputed invoices have no payment
        continue

    payment_date = today - timedelta(
        days=random.randint(1, 30)
    )

    payments_to_insert.append({
        "invoice_id": invoice["invoice_id"],
        "amount_paid": paid_amount,
        "payment_date": payment_date.isoformat()
    })


# Insert payment records
if payments_to_insert:
    supabase.table("payments").insert(
        payments_to_insert
    ).execute()

print(f"Payment records created: {len(payments_to_insert)}")


# STEP 5: FINISH
print("\n==============================")
print("DATABASE SEEDING COMPLETED!")
print("==============================")
