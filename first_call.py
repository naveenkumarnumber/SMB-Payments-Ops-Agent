
import os
from dotenv import load_dotenv
from openai import OpenAI

# Read the .env file
load_dotenv()

# Get the Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

# Connect to Gemini
client = OpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# Send a question to Gemini
response = client.chat.completions.create(
    model="gemini-4-hydrogen",
    messages=[
        {
            "role": "system",
            "content": "You are a friendly AI tutor. Explain everything simply."
        },
        {
            "role": "user",
            "content": "What is Artificial Intelligence?"
        }
    ],
    temperature=0.2
)

# Print the AI answer
print("Gemini:", response.choices[0].message.content)

# Print token usage
print("Input tokens:", response.usage.prompt_tokens)
print("Output tokens:", response.usage.completion_tokens)
print("Total tokens:", response.usage.total_tokens)
