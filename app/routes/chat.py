from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.core.nova_engine import generate_response

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    session_id: str

@router.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    async def event_stream():
        async for token_json in generate_response(req.message, req.session_id):
            yield token_json
    return StreamingResponse(event_stream(), media_type="text/event-stream")