
import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ValidationError
from datetime import date
from typing import Literal

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)


class Invoice(BaseModel):
    customer: str
    amount: float
    due_date: date
    status: Literal["paid", "unpaid", "overdue"]


invoice_text = """
Customer: Ravi Kumar
Amount: 12000 rupees
Due date: 10 December 2026
Status: Unpaid
"""

try:
    response = client.beta.chat.completions.parse(
        model="gemini-3.5-flash-lite",
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract invoice information. "
                    "Never guess missing information. "
                    "Return only fields supported by the invoice."
                )
            },
            {
                "role": "user",
                "content": invoice_text
            }
        ],
        response_format=Invoice
    )

    invoice = response.choices[0].message.parsed

    if invoice is None:
        raise ValueError("No valid invoice was returned")

    print("Validated invoice:")
    print(invoice.model_dump_json(indent=2))

except (ValidationError, ValueError) as error:
    print("Invoice validation failed:", error)
