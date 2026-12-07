import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in environment variables.")

client = genai.Client(api_key=api_key)



response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Explique o que é RAG em até três frases."
)

print("Resposta:", response.text)

usage = response.usage_metadata

print("\n--- Consumo de tokens ---")
print("Tokens de entrada:", usage.prompt_token_count)
print("Tokens de saída:", usage.candidates_token_count)
print("Total de tokens:", usage.total_token_count)
