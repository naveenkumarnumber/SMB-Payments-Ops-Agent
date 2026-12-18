
from database import get_supabase
from embeddings import embed_text

# Connect to Supabase
supabase = get_supabase()


def search_policy(query, top_k=3):

    # Step 1: Convert the user's question into an embedding
    query_embedding = embed_text(
        query,
        task_type="RETRIEVAL_QUERY"
    )

    # Step 2: Search Supabase for similar policy chunks
    response = supabase.rpc(
        "match_doc_chunks",
        {
            "query_embedding": query_embedding,
            "match_count": top_k
        }
    ).execute()

    # Step 3: Return matching policy chunks
    return response.data


if __name__ == "__main__":

    question = "What is our late fee policy?"

    results = search_policy(question)

    print("\nRelevant policy results:\n")

    for result in results:
        print("Source:", result["source"])
        print("Similarity:", result["similarity"])
        print("Content:", result["content"])
        print("-" * 50)

