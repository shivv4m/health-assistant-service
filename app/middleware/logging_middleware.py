from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
import structlog
import time

logger = structlog.get_logger()

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(
            "request_started",
            method=request.method,
            url=str(request.url),
            client_ip=request.client.host if request.client else None
        )
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        
        # Log response
        logger.info(
            "request_finished",
            method=request.method,
            url=str(request.url),
            status_code=response.status_code,
            duration_s=process_time
        )
        
        return response
