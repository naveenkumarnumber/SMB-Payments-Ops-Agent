
import os
from dotenv import load_dotenv
from google import genai
from google.genai.types import EmbedContentConfig

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def embed_text(text, task_type="RETRIEVAL_DOCUMENT"):

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=768
        )
    )

    vector = response.embeddings[0].values
    return vector


if __name__ == "__main__":

    sample_text = "A late fee may apply after 15 days."

    vector = embed_text(sample_text)

    print("Embedding generated successfully!")
    print("Number of dimensions:", len(vector))
    print("First 5 values:", vector[:5])
