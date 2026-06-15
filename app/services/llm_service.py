from sqlalchemy.ext.asyncio import AsyncSession
from app.services.history_service import HistoryService
from app.chains.chat_chain import build_chat_chain
from app.safety.emergency_checks import check_for_emergency, EMERGENCY_RESPONSE
import time

class LLMService:
    @staticmethod
    async def process_chat(db: AsyncSession, user_id: str, session_id: str, message: str) -> dict:
        start_time = time.time()
        
        # 1. Safety Check
        if check_for_emergency(message):
            latency_ms = (time.time() - start_time) * 1000
            return {
                "session_id": session_id,
                "response": EMERGENCY_RESPONSE,
                "tokens_used": 0,
                "latency_ms": latency_ms
            }
            
        # 2. Get/Create Session & Fetch History
        await HistoryService.get_or_create_session(db, session_id, user_id)
        history = await HistoryService.get_recent_messages(db, session_id, limit=10)
        
        # 3. Save User Message
        await HistoryService.add_message(db, session_id, "user", message)
        
        # 4. Generate Response
        chain = build_chat_chain()
        response_content = await chain.ainvoke({
            "history": history,
            "message": message
        })
        
        # 5. Save AI Message
        await HistoryService.add_message(db, session_id, "assistant", response_content)
        
        latency_ms = (time.time() - start_time) * 1000
        
        return {
            "session_id": session_id,
            "response": response_content,
            "tokens_used": 0, 
            "latency_ms": latency_ms
        }
        
    @staticmethod
    async def process_chat_stream(db: AsyncSession, user_id: str, session_id: str, message: str):
        # 1. Safety Check
        if check_for_emergency(message):
            yield EMERGENCY_RESPONSE
            return
            
        # 2. Get/Create Session & Fetch History
        await HistoryService.get_or_create_session(db, session_id, user_id)
        history = await HistoryService.get_recent_messages(db, session_id, limit=10)
        
        # 3. Save User Message
        await HistoryService.add_message(db, session_id, "user", message)
        
        # 4. Stream Response
        chain = build_chat_chain()
        full_response = ""
        
        async for chunk in chain.astream({
            "history": history,
            "message": message
        }):
            full_response += chunk
            yield chunk
            
        # 5. Save AI Message
        await HistoryService.add_message(db, session_id, "assistant", full_response)
