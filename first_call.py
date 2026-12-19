import os 
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()


api_key = os.getenv("GEMINI_API_KEY")

client = OpenAI(
    api_key=api_key,base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)
q=input("Enter your question :")
response = client.chat.completions.create(
    model="gemini-3.5-flash-lite",
    messages=[
        {

            "role": "system",
            "content": "You are a friendly AI tutor. Explain everything simply."
        },
        {
            "role": "user",
            "content": q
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