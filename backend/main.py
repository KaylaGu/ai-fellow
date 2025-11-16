"""
Main FastAPI application for Voice-Based AI Assistant for Physicians
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from database.models import init_db
from services.voice_service import VoiceService
from services.ai_service import AIService
from services.style_learner import StyleLearner
from services.emotion_processor import EmotionProcessor
from api.routes import router

load_dotenv()

# Initialize services
voice_service = VoiceService()
ai_service = AIService()
style_learner = StyleLearner()
emotion_processor = EmotionProcessor()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and services on startup"""
    init_db()
    await style_learner.initialize()
    yield
    # Cleanup on shutdown
    await style_learner.cleanup()


app = FastAPI(
    title="Physician AI Assistant",
    description="Voice-based AI assistant specializing in personalized writing and emotion processing",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)


@app.get("/")
async def root():
    return {
        "message": "Physician AI Assistant API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "voice": "/api/voice/transcribe",
            "chat": "/api/chat",
            "websocket": "/ws"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "services": {
        "voice": voice_service.is_ready(),
        "ai": ai_service.is_ready(),
        "style_learner": style_learner.is_ready(),
        "emotion_processor": emotion_processor.is_ready()
    }}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

