from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

print("API key found:", bool(api_key))
print("Model:", model)

if api_key:
    from google import genai
    client = genai.Client(api_key=api_key)
    try:
        response = client.models.generate_content(
            model=model,
            contents="Say 'hello NOVA' exactly once."
        )
        print("Success! Response:", response.text)
    except Exception as e:
        print("ERROR:", repr(e))