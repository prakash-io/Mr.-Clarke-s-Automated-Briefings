import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ Error: No API key found.")
    exit(1)

genai.configure(api_key=api_key)

print("Detailed model listing...")
try:
    for m in genai.list_models():
        print(f"Name: {m.name}")
        print(f"  Display Name: {m.display_name}")
        print(f"  Description: {m.description}")
        print(f"  Methods: {m.supported_generation_methods}")
        print("-" * 20)
except Exception as e:
    print(f"❌ Error listing models: {e}")
