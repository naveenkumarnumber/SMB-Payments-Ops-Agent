
import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# 1. Connect to Gemini
client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# 2. Our Python tool
def calculate_late_fee(amount, days_overdue):

    if amount < 0 or days_overdue < 0:
        raise ValueError("Inputs cannot be negative")

    fee = amount * 0.01 * days_overdue / 30

    return round(fee, 2)


# 3. Describe our tool to Gemini
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate_late_fee",
            "description": (
                "Calculate the late fee for an overdue invoice. "
                "Use this tool for late fee calculations."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "days_overdue": {"type": "integer"}
                },
                "required": ["amount", "days_overdue"]
            }
        }
    }
]

# 4. User's question
messages = [
    {
        "role": "system",
        "content": (
            "You are a finance assistant. "
            "The example late fee is 1% per 30 days, prorated. "
            "Use the calculation tool for all late fee calculations. "
            "Do not invent calculation results."
        )
    },
    {
        "role": "user",
        "content": (
            "Invoice of 12000 rupees is 20 days overdue. "
            "What is the late fee?"
        )
    }
]

# 5. Ask Gemini
response = client.chat.completions.create(
    model="gemini-3.5-flash-lite",
    messages=messages,
    tools=tools,
    tool_choice="auto",
    temperature=0.1
)

# 6. Check Gemini's response
message = response.choices[0].message

print("Gemini requested:", message.tool_calls)

if message.tool_calls:

    # Save Gemini's tool request in conversation
    messages.append(message)

    # 7. Execute the requested Python function
    for tool_call in message.tool_calls:

        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        if function_name == "calculate_late_fee":

            result = calculate_late_fee(
                amount=arguments["amount"],
                days_overdue=arguments["days_overdue"]
            )

            print("Python calculated:", result)

            # 8. Send Python's result back to Gemini
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps({"late_fee": result})
            })

    # 9. Ask Gemini for the final answer
    final_response = client.chat.completions.create(
        model="gemini-3.5-flash-lite",
        messages=messages,
        temperature=0.1
    )

    print("\nFinal answer:")
    print(final_response.choices[0].message.content)

else:
    print("Gemini did not request the tool.")
    print(message.content)

