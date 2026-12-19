
from mcp.server.fastmcp import FastMCP

from tools import (
    list_overdue_invoices,
    get_invoice,
    get_payment_status,
    draft_reminder
)

from rag import search_policy

mcp = FastMCP("Payments Operations Server")


@mcp.tool()
def overdue_invoices(threshold: float = 10000):
    """
    Find customers whose combined overdue invoice
    outstanding balance exceeds the threshold.
    """
    return list_overdue_invoices(threshold)


@mcp.tool()
def invoice_details(invoice_id: int):
    """Retrieve details of an invoice using its ID."""

    if invoice_id <= 0:
        return {"error": "Invalid invoice ID"}

    return get_invoice(invoice_id)


@mcp.tool()
def payment_status(invoice_id: int):
    """Check total paid and remaining balance for an invoice."""

    if invoice_id <= 0:
        return {"error": "Invalid invoice ID"}

    return get_payment_status(invoice_id)


@mcp.tool()
def create_reminder_draft(customer_id: int, invoice_id: int):
    """Create a pending payment reminder draft. Never send an email."""

    if customer_id <= 0 or invoice_id <= 0:
        return {"error": "Invalid customer or invoice ID"}

    return draft_reminder(customer_id, invoice_id)


@mcp.tool()
def search_payment_policy(query: str):
    """Search company payment policy documents."""

    if not query.strip():
        return {"error": "Query cannot be empty"}

    return search_policy(query, top_k=3)


if __name__ == "__main__":
    mcp.run(transport="stdio")
