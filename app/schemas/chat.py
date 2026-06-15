from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    user_id: str = Field(..., description="Supabase user ID")
    session_id: str = Field(..., description="Unique session ID")
    message: str = Field(..., description="The user's message")

class ChatResponse(BaseModel):
    session_id: str
    response: str
    tokens_used: Optional[int] = None
    latency_ms: Optional[float] = None
