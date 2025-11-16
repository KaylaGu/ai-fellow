"""
AI service for LLM interactions
"""
import openai
import os
from typing import Optional, List, Dict
from dotenv import load_dotenv

load_dotenv()


class AIService:
    """Handles AI/LLM interactions"""
    
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
        self._ready = False
        self._initialize()
    
    def _initialize(self):
        """Initialize AI service"""
        try:
            if os.getenv("OPENAI_API_KEY"):
                self._ready = True
            else:
                print("Warning: OPENAI_API_KEY not found. AI service may not work.")
        except Exception as e:
            print(f"Error initializing AI service: {e}")
    
    def is_ready(self) -> bool:
        """Check if service is ready"""
        return self._ready
    
    async def generate_response(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict]] = None,
        system_prompt: Optional[str] = None,
        style_guidance: Optional[str] = None,
        emotion_context: Optional[Dict] = None
    ) -> str:
        """
        Generate AI response with context
        
        Args:
            user_message: Current user message
            conversation_history: Previous conversation messages
            system_prompt: System prompt for the AI
            style_guidance: Guidance for writing style
            emotion_context: Context about user's emotional state
            
        Returns:
            AI generated response
        """
        try:
            messages = []
            
            # Build system prompt
            base_system_prompt = """You are a specialized AI assistant for physicians. You excel at:
1. Understanding and adapting to the physician's unique communication style
2. Processing emotions and engaging in therapeutic conversations about difficult feelings

Be empathetic, professional, and adapt your communication style to match the physician's preferences."""
            
            if style_guidance:
                base_system_prompt += f"\n\nWriting Style Guidance:\n{style_guidance}"
            
            if emotion_context:
                base_system_prompt += f"\n\nEmotion Context: {emotion_context.get('summary', '')}"
            
            if system_prompt:
                base_system_prompt = system_prompt
            
            messages.append({"role": "system", "content": base_system_prompt})
            
            # Add conversation history
            if conversation_history:
                messages.extend(conversation_history)
            
            # Add current message
            messages.append({"role": "user", "content": user_message})
            
            # Generate response
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            error_msg = str(e)
            # Handle rate limit/quota errors gracefully
            if "429" in error_msg or "quota" in error_msg.lower() or "insufficient_quota" in error_msg.lower():
                raise Exception("OpenAI API quota exceeded. Please check your billing and plan details at https://platform.openai.com/account/billing")
            raise Exception(f"Error generating AI response: {error_msg}")

