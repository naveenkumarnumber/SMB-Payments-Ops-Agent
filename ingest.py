
from pathlib import Path
import tiktoken

from database import get_supabase
from embeddings import embed_text


# Connect to Supabase
supabase = get_supabase()

# Locate the policies folder
POLICY_FOLDER = Path(__file__).parent / "policies"


# Step 1: Split document into chunks
def chunk_text(document, size=500, overlap=75):
    tokenizer = tiktoken.get_encoding("cl100k_base")
    tokens = tokenizer.encode(document)

    chunks = []
    start = 0

    while start < len(tokens):
        end = start + size

        chunk = tokenizer.decode(tokens[start:end])
        chunks.append(chunk)

        if end >= len(tokens):
            break

        start = end - overlap

    return chunks


# Step 2: Read policy files and store their embeddings
def ingest_policies():

    files = list(POLICY_FOLDER.glob("*.md"))

    if not files:
        print("No policy files found!")
        return

    print(f"Found {len(files)} policy files.")

    for file_path in files:

        print(f"\nProcessing: {file_path.name}")

        # Read the policy document
        document = file_path.read_text(encoding="utf-8")

        # Split document into chunks
        chunks = chunk_text(document)

        print(f"Created {len(chunks)} chunks.")

        # Generate embeddings and save to Supabase
        for index, chunk in enumerate(chunks):

            vector = embed_text(
                chunk,
                task_type="RETRIEVAL_DOCUMENT"
            )

            record = {
                "content": chunk,
                "source": file_path.name,
                "heading": None,
                "chunk_index": index,
                "embedding": vector
            }

            supabase.table("doc_chunks").insert(record).execute()

            print(f"Saved chunk {index + 1}")

    print("\nPolicy ingestion completed successfully!")


# Step 3: Run the ingestion process
if __name__ == "__main__":
    ingest_policies()
