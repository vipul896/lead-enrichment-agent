import google.generativeai as genai

# PASTE YOUR API KEY HERE OR ENTER IT WHEN PROMPTED
import os

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    API_KEY = input("Enter your Gemini API Key: ").strip()

if not API_KEY:
    print("API Key is required to check models.")
    exit(1)

genai.configure(api_key=API_KEY)

print("--- Checking Available Models ---")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ Found: {m.name}")
except Exception as e:
    print(f"❌ Error: {e}")