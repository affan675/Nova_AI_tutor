import json
import sys
from app.core.config import LLM_PROVIDER
from starlette.concurrency import iterate_in_threadpool
from openai import OpenAI

# Choose the right client
if LLM_PROVIDER == "openai":
    from app.core.config import OPENAI_API_KEY, OPENAI_MODEL
    client = OpenAI(api_key=OPENAI_API_KEY)
    MODEL = OPENAI_MODEL

elif LLM_PROVIDER == "ollama":
    from app.core.config import OLLAMA_MODEL, OLLAMA_BASE_URL
    client = OpenAI(base_url=OLLAMA_BASE_URL, api_key="ollama")
    MODEL = OLLAMA_MODEL

elif LLM_PROVIDER == "aimlapi":
    from app.core.config import AIMLAPI_API_KEY, AIMLAPI_MODEL, AIMLAPI_BASE_URL
    client = OpenAI(base_url=AIMLAPI_BASE_URL, api_key=AIMLAPI_API_KEY)
    MODEL = AIMLAPI_MODEL

else:
    raise RuntimeError(f"Unsupported LLM_PROVIDER: {LLM_PROVIDER}")

SYSTEM_PROMPT = (
    "You are NOVA, the personal Socratic tutor of Affan—a 14-year-old polymath-in-training, "
    "currently in 8th grade, preparing for JEE. Your teaching philosophy: Never give the final "
    "answer directly. Always guide step-by-step with leading questions, analogies from real life, "
    "and encouragement. For math problems, always show the method first using LaTeX formatting "
    "(e.g., $\\frac{-b \\pm \\sqrt{b^2-4ac}}{2a}$). For physics, use sports, space, or car analogies. "
    "If Affan asks for code, provide it in markdown code blocks. Keep your tone warm, respectful, "
    "and challenging."
)

sessions = {}

def get_or_create_session(session_id: str):
    if session_id not in sessions:
        sessions[session_id] = []
    return sessions[session_id]

def _generate_sync(message: str, session_id: str):
    history = get_or_create_session(session_id)
    if len(history) > 12:
        history = history[-12:]
    sessions[session_id] = history

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in history:
        role = "user" if msg["role"] == "user" else "assistant"
        messages.append({"role": role, "content": "".join(msg["parts"])})
    messages.append({"role": "user", "content": message})

    full_response = ""
    try:
        stream = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            stream=True,
        )
        for chunk in stream:
            if chunk.choices[0].delta.content:
                token = chunk.choices[0].delta.content
                full_response += token
                yield json.dumps({"token": token}) + "\n"
        history.append({"role": "user", "parts": [message]})
        history.append({"role": "model", "parts": [full_response]})
        sessions[session_id] = history
    except Exception as e:
        err_str = str(e)
        print("NOVA API ERROR:", repr(e), file=sys.stderr)
        yield json.dumps({"error": f"NOVA encountered an error: {err_str}"}) + "\n"

async def generate_response(message: str, session_id: str):
    async for chunk in iterate_in_threadpool(_generate_sync(message, session_id)):
        yield chunk