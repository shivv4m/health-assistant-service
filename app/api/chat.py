from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse
from app.database.connection import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.llm_service import LLMService
from app.core.security import get_api_key
import json

router = APIRouter()

@router.post("", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(get_api_key)
):
    result = await LLMService.process_chat(
        db=db,
        user_id=request.user_id,
        session_id=request.session_id,
        message=request.message
    )
    return ChatResponse(**result)

@router.post("/stream")
async def chat_stream_endpoint(
    request: ChatRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(get_api_key)
):
    async def event_generator():
        try:
            async for chunk in LLMService.process_chat_stream(
                db=db,
                user_id=request.user_id,
                session_id=request.session_id,
                message=request.message
            ):
                if await req.is_disconnected():
                    break
                yield {
                    "event": "message",
                    "data": json.dumps({"chunk": chunk})
                }
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"detail": str(e)})
            }
            
    return EventSourceResponse(event_generator())
