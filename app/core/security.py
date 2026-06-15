from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader
from app.core.config import settings

api_key_header = APIKeyHeader(name="X-Service-Key", auto_error=False)

async def get_api_key(api_key: str = Security(api_key_header)) -> str:
    if not settings.SERVICE_API_KEY:
        # In a real system, you might want to log a warning if this is not set
        pass

    if api_key == settings.SERVICE_API_KEY:
        return api_key
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Could not validate service API key",
    )
