
from database import supabase
from datetime import date


def get_invoice(invoice_id):
    result = (
        supabase.table("invoices")
        .select("*")
        .eq("invoice_id", invoice_id)
        .execute()
    )

    if not result.data:
        return {"error": "Invoice not found"}

    return result.data[0]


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
        for p in payments.data
    )

    total = float(invoice["amount"])
    remaining = total - paid

    return {
        "invoice_id": invoice_id,
        "total": total,
        "paid": paid,
        "remaining": remaining
    }


def list_overdue_invoices():
    today = date.today()

    invoices = (
        supabase.table("invoices")
        .select("*")
        .lt("due_date", today.isoformat())
        .neq("status", "disputed")
        .execute()
    )

    overdue = []

    for invoice in invoices.data:
        payment = get_payment_status(invoice["invoice_id"])

        remaining = payment["remaining"]

        if remaining <= 0:
            continue

        days = (
            today -
            date.fromisoformat(invoice["due_date"])
        ).days

        customer = (
            supabase.table("customers")
            .select("*")
            .eq("customer_id", invoice["customer_id"])
            .execute()
        )

        overdue.append({
            "invoice_id": invoice["invoice_id"],
            "customer_id": invoice["customer_id"],
            "customer": customer.data[0]["name"],
            "email": customer.data[0]["email"],
            "outstanding": remaining,
            "days_overdue": days
        })

    return overdue


def draft_reminder(customer_id, invoice_id):
    invoice = get_invoice(invoice_id)

    if "error" in invoice:
        return invoice

    payment = get_payment_status(invoice_id)

    if payment["remaining"] <= 0:
        return {"error": "No outstanding balance"}

    customer = (
        supabase.table("customers")
        .select("*")
        .eq("customer_id", customer_id)
        .execute()
    )

    if not customer.data:
        return {"error": "Customer not found"}

    name = customer.data[0]["name"]

    message = (
        f"Dear {name},\n\n"
        f"Your invoice {invoice_id} has an "
        f"outstanding balance of "
        f"Rs. {payment['remaining']:.2f}.\n\n"
        "Please arrange payment at your earliest "
        "convenience.\n\nThank you."
    )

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
