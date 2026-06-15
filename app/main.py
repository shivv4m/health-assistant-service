from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
import structlog
from app.api import chat, health
from app.core.config import settings
from app.middleware.logging_middleware import LoggingMiddleware

# Setup structlog
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_log_level,
        structlog.processors.JSONRenderer()
    ]
)
logger = structlog.get_logger()

app = FastAPI(
    title="AI Health Assistant Service",
    description="Microservice for handling AI health assistant interactions",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Logging
app.add_middleware(LoggingMiddleware)

# Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

# Include Routers
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(health.router, prefix="/health", tags=["Health"])

# Serve frontend
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
async def serve_frontend():
    return FileResponse("app/static/index.html")

@app.get("/api/key")
async def serve_key():
    if settings.ENVIRONMENT == "development":
        return {"key": settings.SERVICE_API_KEY}
    return {"key": ""}

@app.on_event("startup")
async def startup_event():
    logger.info("Starting AI Health Assistant Service")
