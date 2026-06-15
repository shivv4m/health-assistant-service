from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from app.core.config import settings
from app.prompts.health_assistant import get_chat_prompt

def get_llm():
    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model_name=settings.GROQ_MODEL,
        temperature=0.3, # Low temp for factual consistency
        max_tokens=1024,
        max_retries=3,
        request_timeout=30.0
    )

def build_chat_chain():
    llm = get_llm()
    prompt = get_chat_prompt()
    output_parser = StrOutputParser()
    
    chain = prompt | llm | output_parser
    return chain
