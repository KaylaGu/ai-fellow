"""
API routes for the Physician AI Assistant
"""
from fastapi import APIRouter, File, UploadFile, HTTPException, WebSocket, WebSocketDisconnect, Depends
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import json
import io

from services.voice_service import VoiceService
from services.ai_service import AIService
from services.style_learner import StyleLearner
from services.emotion_processor import EmotionProcessor
from database.models import get_session, Conversation, WritingSample, EmotionSession

router = APIRouter(prefix="/api", tags=["api"])

# Initialize services (these will be injected)
voice_service = VoiceService()
ai_service = AIService()
style_learner = StyleLearner()
emotion_processor = EmotionProcessor()


class ChatRequest(BaseModel):
    message: str
    user_id: Optional[int] = None
    mode: Optional[str] = "general"  # "general" or "emotion"


class ChatResponse(BaseModel):
    response: str
    emotion_analysis: Optional[Dict] = None
    style_guidance: Optional[str] = None


@router.post("/voice/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """Transcribe audio file to text"""
    try:
        # Save uploaded file temporarily
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Transcribe
        transcript = await voice_service.transcribe_audio(temp_path)
        
        # Clean up
        import os
        os.remove(temp_path)
        
        return {"transcript": transcript}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/voice/synthesize")
async def synthesize_speech(request: ChatRequest):
    """Convert text to speech"""
    try:
        audio_data = await voice_service.text_to_speech(request.message)
        return StreamingResponse(
            io.BytesIO(audio_data),
            media_type="audio/mpeg",
            headers={"Content-Disposition": "attachment; filename=speech.mp3"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint with style learning and emotion processing"""
    db = None
    try:
        db = get_session()
        
        # Get conversation history
        conversations = db.query(Conversation).filter(
            Conversation.user_id == request.user_id
        ).order_by(Conversation.created_at.desc()).limit(10).all()
        
        conversation_history = []
        for conv in reversed(conversations):
            conversation_history.append({"role": "user", "content": conv.transcript})
            conversation_history.append({"role": "assistant", "content": conv.ai_response})
        
        # Analyze emotions if in emotion mode
        emotion_analysis = None
        if request.mode == "emotion":
            emotion_analysis = await emotion_processor.analyze_emotions(request.message)
        
        # Get style guidance (with error handling)
        style_guidance = "No specific style patterns detected yet."
        try:
            if not style_learner.is_ready():
                await style_learner.initialize()
            style_guidance = await style_learner.generate_style_guidance(request.user_id)
        except Exception as style_error:
            print(f"Warning: Style guidance error (non-critical): {style_error}")
            # Continue without style guidance
        
        # Generate response
        try:
            if request.mode == "emotion" and emotion_analysis:
                result = await emotion_processor.generate_therapeutic_response(
                    request.message,
                    emotion_analysis,
                    conversation_history
                )
                ai_response = result["response"]
            else:
                ai_response = await ai_service.generate_response(
                    request.message,
                    conversation_history,
                    style_guidance=style_guidance,
                    emotion_context=emotion_analysis
                )
        except Exception as api_error:
            error_msg = str(api_error)
            # If it's a quota error, provide helpful message
            if "quota" in error_msg.lower() or "429" in error_msg:
                ai_response = "I'm sorry, but I'm currently unable to respond due to API quota limitations. Please check your OpenAI account billing at https://platform.openai.com/account/billing to add credits or upgrade your plan."
            else:
                # For other errors, still try to provide a response
                ai_response = f"I encountered an error: {error_msg}. Please try again or check your API configuration."
        
        # Save conversation
        conversation = Conversation(
            user_id=request.user_id,
            transcript=request.message,
            ai_response=ai_response,
            emotion_scores=emotion_analysis
        )
        db.add(conversation)
        
        # Learn from user's writing style (with error handling)
        try:
            if style_learner.is_ready():
                await style_learner.add_writing_sample(
                    request.message,
                    user_id=request.user_id,
                    metadata={"source": "conversation", "mode": request.mode}
                )
        except Exception as learn_error:
            print(f"Warning: Style learning error (non-critical): {learn_error}")
            # Continue without learning this sample
        
        db.commit()
        
        return ChatResponse(
            response=ai_response,
            emotion_analysis=emotion_analysis,
            style_guidance=style_guidance
        )
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in chat endpoint: {error_details}")
        if db:
            db.rollback()
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")
    finally:
        if db:
            db.close()


@router.get("/style/analyze")
async def analyze_style(user_id: Optional[int] = None):
    """Analyze user's writing style"""
    # Handle empty string as None
    if user_id == "":
        user_id = None
    try:
        if not style_learner.is_ready():
            await style_learner.initialize()
        analysis = await style_learner.analyze_style(user_id)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class WritingSampleRequest(BaseModel):
    content: str
    user_id: Optional[int] = None
    source: Optional[str] = None


@router.post("/style/add-sample")
async def add_writing_sample(request: WritingSampleRequest):
    """Add a writing sample for style learning"""
    try:
        if not style_learner.is_ready():
            await style_learner.initialize()
        await style_learner.add_writing_sample(
            request.content,
            user_id=request.user_id,
            metadata={"source": request.source or "manual"}
        )
        
        # Also save to database
        db = get_session()
        sample = WritingSample(
            user_id=request.user_id,
            content=request.content,
            source=request.source or "manual"
        )
        db.add(sample)
        db.commit()
        db.close()
        
        return {"status": "success", "message": "Writing sample added"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class EmotionAnalysisRequest(BaseModel):
    text: str


@router.post("/emotion/analyze")
async def analyze_emotion(request: EmotionAnalysisRequest):
    """Analyze emotions in text"""
    try:
        analysis = await emotion_processor.analyze_emotions(request.text)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations")
async def get_conversations(user_id: Optional[int] = None, limit: int = 20):
    """Get conversation history"""
    try:
        # Handle empty string as None
        if user_id == "":
            user_id = None
            
        db = get_session()
        query = db.query(Conversation)
        
        if user_id:
            query = query.filter(Conversation.user_id == user_id)
        
        conversations = query.order_by(Conversation.created_at.desc()).limit(limit).all()
        
        result = [
            {
                "id": conv.id,
                "transcript": conv.transcript,
                "ai_response": conv.ai_response,
                "emotion_scores": conv.emotion_scores,
                "created_at": conv.created_at.isoformat()
            }
            for conv in conversations
        ]
        
        db.close()
        return {"conversations": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time voice interaction"""
    await websocket.accept()
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_json()
            
            message_type = data.get("type")
            
            if message_type == "text":
                # Handle text message
                user_message = data.get("message", "")
                user_id = data.get("user_id")
                mode = data.get("mode", "general")
                
                # Process chat
                chat_request = ChatRequest(
                    message=user_message,
                    user_id=user_id,
                    mode=mode
                )
                
                # Get response
                response = await chat(chat_request)
                
                # Send response
                await websocket.send_json({
                    "type": "response",
                    "data": response.dict()
                })
                
            elif message_type == "audio":
                # Handle audio (would need audio processing)
                await websocket.send_json({
                    "type": "error",
                    "message": "Audio processing via WebSocket not yet implemented"
                })
            
    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })

