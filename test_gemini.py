import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load from .env file if it exists
load_dotenv()

# Prioritize GEMINI_API_KEY as per user request, then fall back to GOOGLE_API_KEY
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ Error: No API key found. Please set GEMINI_API_KEY in your .env file.")
    exit(1)

genai.configure(api_key=api_key)

# We use gemini-flash-latest which should point to a stable flash model
model_name = "gemini-flash-latest"
print(f"🔄 Testing Gemini API with model: {model_name}...")

try:
    model = genai.GenerativeModel(model_name)
    response = model.generate_content(
        "Create a 5 slide presentation outline about Artificial Intelligence."
    )

    print("\n✅ Success! Gemini Response:")
    print("-" * 30)
    print(response.text)
    print("-" * 30)
except Exception as e:
    print(f"❌ Error during generation: {e}")
