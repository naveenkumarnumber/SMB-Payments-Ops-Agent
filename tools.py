
from database import supabase
from datetime import date


# 1. Get invoice details
def get_invoice(invoice_id):
    if not isinstance(invoice_id, int) or invoice_id <= 0:
        return {"error": "Invalid invoice ID"}

    result = (
        supabase.table("invoices")
        .select("*")
        .eq("invoice_id", invoice_id)
        .execute()
    )

    if not result.data:
        return {"error": "Invoice not found"}

    return result.data[0]


# 2. Get payment status
def get_payment_status(invoice_id):
    invoice = get_invoice(invoice_id)

    if "error" in invoice:
        return invoice

    payments = (
        supabase.table("payments")
        .select("amount_paid")
        .eq("invoice_id", invoice_id)
        .execute()
    )

    paid = sum(
        float(p["amount_paid"])
        for p in (payments.data or [])
    )

    total = float(invoice["amount"])
    remaining = total - paid

    return {
        "invoice_id": invoice_id,
        "total": total,
        "paid": paid,
        "remaining": round(remaining, 2)
    }


# 3. List overdue invoices grouped by customer
def list_overdue_invoices(threshold=10000):
    today = date.today()

    invoices = (
        supabase.table("invoices")
        .select("*")
        .lt("due_date", today.isoformat())
        .neq("status", "disputed")
        .execute()
    )

    customers = {}

    for invoice in (invoices.data or []):
        invoice_id = invoice["invoice_id"]
        customer_id = invoice["customer_id"]

        # Calculate actual outstanding balance
        payment = get_payment_status(invoice_id)

        if "error" in payment:
            continue

        remaining = payment["remaining"]

        if remaining <= 0:
            continue

        days = (
            today - date.fromisoformat(invoice["due_date"])
        ).days

        # Fetch customer details once
        if customer_id not in customers:
            customer = (
                supabase.table("customers")
                .select("customer_id, name, email")
                .eq("customer_id", customer_id)
                .execute()
            )

            if not customer.data:
                continue

            customers[customer_id] = {
                "customer_id": customer_id,
                "customer": customer.data[0]["name"],
                "email": customer.data[0]["email"],
                "invoices": [],
                "total_outstanding": 0.0
            }

        customers[customer_id]["invoices"].append({
            "invoice_id": invoice_id,
            "outstanding": remaining,
            "days_overdue": days
        })

        customers[customer_id]["total_outstanding"] += remaining

    # Apply threshold after customer-level aggregation
    result = []

    for customer in customers.values():
        customer["total_outstanding"] = round(
            customer["total_outstanding"], 2
        )

        if customer["total_outstanding"] > threshold:
            result.append(customer)

    return sorted(
        result,
        key=lambda x: x["total_outstanding"],
        reverse=True
    )


# 4. Create payment reminder draft
def draft_reminder(customer_id, invoice_id):

    # Validate IDs
    if (
        not isinstance(customer_id, int)
        or customer_id <= 0
        or not isinstance(invoice_id, int)
        or invoice_id <= 0
    ):
        return {"error": "Invalid customer or invoice ID"}

    # Get invoice
    invoice = get_invoice(invoice_id)

    if "error" in invoice:
        return invoice

    # Verify customer owns this invoice
    if invoice["customer_id"] != customer_id:
        return {"error": "Customer does not own this invoice"}

    # Check actual payment records
    payment = get_payment_status(invoice_id)

    if "error" in payment:
        return payment

    if payment["remaining"] <= 0:
        return {"error": "No outstanding balance"}

    # Get customer details
    customer = (
        supabase.table("customers")
        .select("*")
        .eq("customer_id", customer_id)
        .execute()
    )

    if not customer.data:
        return {"error": "Customer not found"}

    name = customer.data[0]["name"]

    # Prepare reminder message
    message = (
        f"Dear {name},\n\n"
        f"Your invoice {invoice_id} has an "
        f"outstanding balance of "
        f"Rs. {payment['remaining']:.2f}.\n\n"
        "Please arrange payment at your earliest "
        "convenience.\n\n"
        "Thank you."
    )

    # Save draft as pending
    result = supabase.table(
        "reminder_drafts"
    ).insert({
        "customer_id": customer_id,
        "invoice_id": invoice_id,
        "message": message,
        "status": "pending"
    }).execute()

    return {
        "status": "Draft saved",
        "draft": result.data
    }
