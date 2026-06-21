import os
from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

if LLM_PROVIDER == "openai":
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    if not OPENAI_API_KEY:
        raise ValueError("NOVA ERROR: OPENAI_API_KEY not found in .env file.")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

elif LLM_PROVIDER == "ollama":
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

elif LLM_PROVIDER == "aimlapi":
    AIMLAPI_API_KEY = os.getenv("AIMLAPI_API_KEY")
    if not AIMLAPI_API_KEY:
        raise ValueError("NOVA ERROR: AIMLAPI_API_KEY not found in .env file.")
    AIMLAPI_MODEL = os.getenv("AIMLAPI_MODEL", "openai/gpt-4o-mini")
    AIMLAPI_BASE_URL = os.getenv("AIMLAPI_BASE_URL", "https://api.aimlapi.com/v1")

else:
    raise ValueError(f"Unknown LLM_PROVIDER: {LLM_PROVIDER}")