
import os
import json
import time

from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    list_overdue_invoices,
    get_invoice,
    get_payment_status,
    draft_reminder
)

from database import supabase
from rag import search_policy




# =====================================
# 1. LOAD ENVIRONMENT VARIABLES
# =====================================

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    timeout=60.0,
    max_retries=2
)

# client = OpenAI(
#     api_key=os.getenv("GEMINI_API_KEY"),
#     base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
# )

# MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
MODEL = "gemini-3-flash-preview"

MAX_STEPS = 8


# =====================================
# 2. DEFINE AVAILABLE TOOLS
# =====================================


# =====================================
# 2. DEFINE AVAILABLE TOOLS
# =====================================

tool_definitions = [

    {
        "type": "function",
        "function": {
            "name": "list_overdue_invoices",
            "description": "Find all overdue invoices and their outstanding balances.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_invoice",
            "description": "Get invoice details using invoice ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "invoice_id": {
                        "type": "integer"
                    }
                },
                "required": ["invoice_id"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_payment_status",
            "description": "Check total payments and remaining balance of an invoice.",
            "parameters": {
                "type": "object",
                "properties": {
                    "invoice_id": {
                        "type": "integer"
                    }
                },
                "required": ["invoice_id"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "draft_reminder",
            "description": "Create and save a pending reminder draft. Never send emails.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer"
                    },
                    "invoice_id": {
                        "type": "integer"
                    }
                },
                "required": [
                    "customer_id",
                    "invoice_id"
                ]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "search_policy",
            "description": (
                "Search company policy documents for rules about "
                "payment terms, late fees, disputes, GST invoices "
                "and refunds."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The policy question to search for."
                    }
                },
                "required": ["query"]
            }
        }
    }

]



# =====================================
# 3. MAP TOOL NAMES TO PYTHON FUNCTIONS
# =====================================

available_tools = {

    "list_overdue_invoices": list_overdue_invoices,

    "get_invoice": get_invoice,

    "get_payment_status": get_payment_status,

    "draft_reminder": draft_reminder,

    "search_policy": search_policy

}


# =====================================
# 4. EXECUTE REQUESTED TOOL
# =====================================

def run_tool(tool_name, arguments):

    if tool_name not in available_tools:
        return {"error": "Unknown tool"}

    try:

        result = available_tools[tool_name](**arguments)

        return result

    except Exception as error:

        return {
            "error": str(error)
        }


# =====================================
# 5. SAVE AGENT LOGS TO DATABASE
# =====================================

def log_tool(tool_name, arguments, output, tokens, elapsed):

    try:

        supabase.table("agent_logs").insert({

            "tool_name": tool_name,

            "tool_input": arguments,

            "tool_output": output,

            "tokens": tokens,

            "execution_time_ms": elapsed

        }).execute()

    except Exception as error:

        print("Logging error:", error)


# =====================================
# 6. MAIN AGENT LOOP
# =====================================

def run_agent(question):

    messages = [

        {
            "role": "system",

            "content": """
            You are a professional SMB Payments Operations Agent.

            Your job is to help businesses manage overdue invoices.

            RULES:

            1. Use database tools to retrieve information.
            2. Never invent customer or invoice information.
            3. Check payment status before reporting balances.
            4. Calculate outstanding amounts using tool results.
            5. Exclude disputed invoices.
            6. Find customers with outstanding balances
            greater than Rs. 10000 when requested.
            7. Rank customers by outstanding amount.
            8. When asked, create reminder drafts for the top 3.
            9. Never send emails.
            10. Never mark invoices as paid.
            11. Explain your results clearly.
            12. If information is missing, explain it.
            13. Use search_policy for questions about company policies.
            14. For late fee decisions, check invoice details and payment
            status using database tools, and retrieve the relevant policy.
            15. Cite the policy filename when using retrieved policy information.
            16. Answer policy questions only from retrieved policy documents.
            17. If the policy documents do not contain the answer, say so.

            Always use the available tools when database
            information is required.
            """
        },

        {
            "role": "user",
            "content": question
        }

    ]

    total_tokens = 0

    # Repeat until final answer or maximum steps

    for step in range(MAX_STEPS):

        print(f"\n========== STEP {step + 1} ==========")

        try:

            # Send conversation to Gemini

            response = client.chat.completions.create(

                model=MODEL,

                messages=messages,

                tools=tool_definitions,

                tool_choice="auto",

                temperature=0.1

            )

        except Exception as error:

            print("Gemini API error:", error)

            return "Agent stopped because of an API error."

        # Track token usage

        step_tokens = (
            response.usage.total_tokens
            if response.usage else 0
        )

        total_tokens += step_tokens

        assistant_message = response.choices[0].message

        # Save assistant response in conversation

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Check whether Gemini requested a tool

        if not assistant_message.tool_calls:

            print("\nAgent completed successfully.")

            print("Total tokens:", total_tokens)

            return assistant_message.content

        # Execute all requested tools

        for index, tool_call in enumerate(
            assistant_message.tool_calls
        ):

            tool_name = tool_call.function.name

            try:

                arguments = json.loads(
                    tool_call.function.arguments
                )

            except (json.JSONDecodeError, TypeError):

                arguments = {}

                result = {
                    "error": "Invalid tool arguments"
                }

            else:

                print("\nTool requested:", tool_name)

                print("Arguments:", arguments)

                start_time = time.time()

                result = run_tool(
                    tool_name,
                    arguments
                )

                elapsed = int(
                    (time.time() - start_time) * 1000
                )

                print("Tool result:", result)

                # Log execution

                log_tool(
                    tool_name,
                    arguments,
                    result,
                    step_tokens if index == 0 else 0,
                    elapsed
                )

            # Send tool result back to Gemini

            messages.append({

                "role": "tool",

                "tool_call_id": tool_call.id,

                "content": json.dumps(
                    result,
                    default=str
                )

            })

    print("\nMaximum agent steps reached.")

    return "Agent stopped: maximum step limit reached."


# =====================================
# 7. RUN THE AGENT
# =====================================

if __name__ == "__main__":

    print("\n================================")
    print(" SMB PAYMENTS OPERATIONS AGENT")
    print("================================")

    question = input("\nAsk your payments agent: ")

    answer = run_agent(question)

    print("\n========== FINAL ANSWER ==========")

    print(answer)
