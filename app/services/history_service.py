from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from app.models.chat import ChatSession, ChatMessage
from typing import List

class HistoryService:
    @staticmethod
    async def get_or_create_session(db: AsyncSession, session_id: str, user_id: str) -> ChatSession:
        result = await db.execute(select(ChatSession).filter(ChatSession.id == session_id))
        session = result.scalars().first()
        
        if not session:
            session = ChatSession(id=session_id, user_id=user_id)
            db.add(session)
            await db.commit()
            await db.refresh(session)
            
        return session

    @staticmethod
    async def get_recent_messages(db: AsyncSession, session_id: str, limit: int = 10) -> List[BaseMessage]:
        result = await db.execute(
            select(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(desc(ChatMessage.created_at))
            .limit(limit)
        )
        # Reverse to get chronological order
        db_messages = result.scalars().all()[::-1]
        
        lc_messages = []
        for msg in db_messages:
            if msg.role == "user":
                lc_messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                lc_messages.append(AIMessage(content=msg.content))
        return lc_messages

    @staticmethod
    async def add_message(db: AsyncSession, session_id: str, role: str, content: str):
        message = ChatMessage(session_id=session_id, role=role, content=content)
        db.add(message)
        await db.commit()
