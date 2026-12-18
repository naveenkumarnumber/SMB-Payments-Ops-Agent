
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
