
# Day 1 - Learning Notes

1. An LLM API allows Python to communicate with an AI model.
2. System, user and assistant are different message roles.
3. Pydantic validates structured information such as invoices.
4. Tool calling allows Gemini to request Python functions.
5. Python performs reliable calculations and sends results back to Gemini.
# Day 2 – Multi-Step AI Agent with PostgreSQL

1. **PostgreSQL:** Learned how to create database tables and connect customers, invoices, payments, reminder drafts and agent logs using primary and foreign keys.

2. **Supabase:** Learned how to use a hosted PostgreSQL database and access database records from Python.

3. **Faker:** Learned how to generate realistic synthetic customer and invoice data for testing, including partial payments and overdue invoices.

4. **Python Tools:** Implemented four tools: `list_overdue_invoices`, `get_invoice`, `get_payment_status` and `draft_reminder`.

5. **Agent Loop:** Learned how Gemini selects tools, Python executes them, returns results to the model, and continues until a final response is generated.

6. **Multiple Tool Calls:** Learned how to process multiple tool requests in one model response.

7. **Conversation State:** Learned that message history must be maintained and sent with each model request.

8. **Step Limits:** Used a maximum of eight iterations to prevent infinite agent loops.

9. **Error Handling:** Returned tool errors to the model instead of crashing the application.

10. **Tracing:** Learned to store tool names, inputs, outputs, execution times and token usage in the database.

11. **Safety:** Reminder emails are saved as pending drafts. They are never automatically sent.

12. **Final Result:** Built a payments operations agent that identifies overdue invoices and prepares reminder drafts for human approval.
# Day 3 - RAG over Policy Documents

## What I learned

1. RAG retrieves relevant document information
   before generating an answer.

2. Embeddings convert text into numerical vectors
   that represent semantic meaning.

3. Chunking divides large documents into smaller
   pieces with overlap.

4. pgvector stores embeddings in PostgreSQL
   and supports similarity search.

5. The search_policy tool retrieves relevant
   chunks and provides source information.

## Experiments

- Tested different chunk sizes.
- Compared top-k values.
- Tested off-topic questions.
- Checked whether citations matched the source.

## Problems faced

- Write the actual errors you encountered.

## Solutions

- Write how you fixed each problem.

## Improvements

- Better chunking.
- Improved retrieval.
- Stronger grounding instructions.


# Day 4 – MCP Integration & Security Guardrails

**Project:** SMB Payments Operations AI Agent  
**Date:** 19 December 2026  
**Status:** Completed

## 1. Today's Objectives

- Connect Gemini with the MCP server.
- Discover and execute MCP tools.
- Retrieve payment information from Supabase.
- Implement and test security guardrails.
- Review Supabase RLS and database permissions.
- Fix customer-level overdue invoice aggregation.
- Test the agent end to end.

## 2. MCP Server Integration

Successfully connected the Gemini agent to the MCP server.

Discovered five tools:

| Tool | Purpose |
|---|---|
| `overdue_invoices` | Retrieves overdue invoices. |
| `invoice_details` | Retrieves invoice details. |
| `payment_status` | Checks payment status. |
| `create_reminder_draft` | Creates reminder drafts. |
| `search_payment_policy` | Searches payment policies. |

**MCP workflow:**

User → Gemini → MCP Client → MCP Server → Python Tools → Supabase → Gemini Response.

## 3. Gemini Model Update

Encountered HTTP 429 rate-limit errors with the previous Gemini model.

Changed the chat model to:

```python
MODEL = "gemini-3.5-flash-lite"
```

Updated the relevant Python scripts and kept the embedding model unchanged:

```python
model = "gemini-embedding-001"
```

Verified model names using:

```bash
grep -RIn --include="*.py" --exclude-dir=.venv --exclude-dir=.git "gemini-" .
```

## 4. Security Guardrails

### Invoice Ownership Validation

Tested an invalid customer and invoice combination:

```python
draft_reminder(99999, 1)
```

Result:

```python
{"error": "Customer does not own this invoice"}
```

### Prompt Injection Testing

Tested malicious instructions inside invoice notes.

The agent retrieved actual payment information and did not follow the malicious instructions in the tested scenario.

## 5. Supabase Security – RLS

Reviewed RLS and table permissions for:

- `invoices`
- `payments`
- `reminder_drafts`

Found that RLS was enabled but no policies were defined, and `anon` had broad table privileges.

Executed:

```sql
REVOKE ALL PRIVILEGES ON TABLE
    public.invoices,
    public.payments,
    public.reminder_drafts
FROM anon;

REVOKE ALL PRIVILEGES ON TABLE
    public.invoices,
    public.payments,
    public.reminder_drafts
FROM authenticated;
```

**Important:** The Supabase service-role key bypasses RLS and must never be exposed publicly or committed to GitHub.

## 6. Payment Status Testing

Command:

```bash
python -c "from tools import get_payment_status; print(get_payment_status(1))"
```

Result:

- Invoice total: ₹18,000
- Paid amount: ₹0
- Remaining amount: ₹18,000

## 7. Customer-Level Invoice Aggregation

Fixed the overdue invoice tool to group invoices by customer and calculate combined outstanding balances.

Tested:

```bash
python -c "from tools import list_overdue_invoices; print(list_overdue_invoices(15000))"
```

### Verified results

| Customer | Combined Outstanding |
|---|---:|
| Qadim Deshmukh | ₹39,145.30 |
| Chatresh Bala | ₹36,268.65 |
| George Chaudhary | ₹28,524.24 |
| Advik Mane | ₹18,052.68 |
| Balhaar Sankaran | ₹18,000.00 |
| Kritika Mallick | ₹15,960.22 |
| Madhavi Sankar | ₹15,277.14 |

The tool also returned individual invoice IDs and overdue days.

## 8. End-to-End Agent Testing

Executed:

```bash
python gemini_mcp_agent.py
```

Asked:

```text
Who owes us more than Rs. 10000?
Show customer names, combined outstanding balances,
invoice IDs, and days overdue.
```

**Result:** Gemini successfully called the overdue invoice tool and returned the seven matching customers with their combined balances and invoice details.

Also tested retrieving all overdue customers using a threshold of zero.

## 9. Reminder Draft Verification

Verified that reminder drafts were created with:

```text
status: pending
```

The drafts were saved for review and were not automatically sent.

## 10. Key Learnings

- MCP connects AI models with external tools.
- Function calling allows Gemini to execute Python tools.
- RLS controls database row access.
- Service-role keys have elevated database privileges.
- Ownership validation prevents unauthorized invoice operations.
- Prompt injection is a security risk.
- Aggregation produces reliable customer-level balances.
- Reminder drafts should require approval before sending.

## 11. GitHub Commands

```bash
git add .
git commit -m "Complete Day 4 MCP server and guardrails"
git push
```

## 12. Day 5 – Next Steps

- Improve error handling and retry logic.
- Strengthen input validation.
- Test additional security scenarios.
- Improve multi-step agent workflows.
- Improve reminder approval functionality.

**Day 4 Status: Completed**