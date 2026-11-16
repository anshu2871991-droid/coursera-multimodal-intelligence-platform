
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)

print("Testing Gemini connection...")

try:
    response = client.models.generate_content(
        model=model,
        contents="Explain Python loops in two simple sentences."
    )

    print("\nGemini Response:")
    print(response.text)
    print("\nGemini API connection successful!")

except Exception as e:
    print("\nGemini API error:")
    print(e)
