"""
Emotion processing service for therapeutic conversations
"""
import openai
import os
from typing import Dict, List, Optional
from dotenv import load_dotenv
import json

load_dotenv()


class EmotionProcessor:
    """Processes emotions and facilitates therapeutic conversations"""
    
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self._ready = False
        self._initialize()
    
    def _initialize(self):
        """Initialize emotion processor"""
        try:
            if os.getenv("OPENAI_API_KEY"):
                self._ready = True
            else:
                print("Warning: OPENAI_API_KEY not found. Emotion processor may not work.")
        except Exception as e:
            print(f"Error initializing emotion processor: {e}")
    
    def is_ready(self) -> bool:
        """Check if service is ready"""
        return self._ready
    
    async def analyze_emotions(self, text: str) -> Dict:
        """
        Analyze emotions in text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with emotion analysis
        """
        try:
            prompt = f"""Analyze the emotional content of the following text. Provide a JSON response with:
1. Primary emotion (one of: joy, sadness, anger, fear, anxiety, stress, frustration, contentment, confusion, hope)
2. Intensity (0-1 scale)
3. Secondary emotions (list)
4. Emotional keywords (list of words/phrases that indicate emotion)
5. Suggested therapeutic approach (brief description)

Text: {text}

Respond only with valid JSON."""
            
            response = self.openai_client.chat.completions.create(
                model=os.getenv("MODEL_NAME", "gpt-3.5-turbo"),
                messages=[
                    {"role": "system", "content": "You are an expert in emotional analysis and therapeutic communication. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            # Fallback to simple analysis
            return {
                "primary_emotion": "neutral",
                "intensity": 0.5,
                "secondary_emotions": [],
                "emotional_keywords": [],
                "suggested_therapeutic_approach": "Supportive listening"
            }
    
    async def generate_therapeutic_response(
        self,
        user_message: str,
        emotion_analysis: Dict,
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Generate therapeutic response based on emotion analysis
        
        Args:
            user_message: User's message
            emotion_analysis: Emotion analysis result
            conversation_history: Previous conversation
            
        Returns:
            Dictionary with response and therapeutic guidance
        """
        try:
            system_prompt = """You are a compassionate AI assistant specialized in helping physicians process difficult emotions. 
Your role is to:
1. Listen actively and validate their feelings
2. Help them explore and understand their emotions
3. Provide gentle guidance without being prescriptive
4. Support them in finding their own insights
5. Be empathetic and non-judgmental

Remember: You're not replacing therapy, but providing a safe space for emotional processing."""
            
            emotion_context = f"""
Emotion Analysis:
- Primary Emotion: {emotion_analysis.get('primary_emotion', 'unknown')}
- Intensity: {emotion_analysis.get('intensity', 0.5)}
- Secondary Emotions: {', '.join(emotion_analysis.get('secondary_emotions', []))}
- Suggested Approach: {emotion_analysis.get('suggested_therapeutic_approach', 'Supportive listening')}
"""
            
            messages = [
                {"role": "system", "content": system_prompt + "\n\n" + emotion_context}
            ]
            
            if conversation_history:
                messages.extend(conversation_history[-5:])  # Last 5 messages for context
            
            messages.append({"role": "user", "content": user_message})
            
            response = self.openai_client.chat.completions.create(
                model=os.getenv("MODEL_NAME", "gpt-3.5-turbo"),
                messages=messages,
                temperature=0.8,  # Higher temperature for more empathetic responses
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content
            
            return {
                "response": ai_response,
                "emotion_analysis": emotion_analysis,
                "therapeutic_approach": emotion_analysis.get("suggested_therapeutic_approach", "Supportive listening")
            }
            
        except Exception as e:
            error_msg = str(e)
            # Handle rate limit/quota errors gracefully
            if "429" in error_msg or "quota" in error_msg.lower() or "insufficient_quota" in error_msg.lower():
                raise Exception("OpenAI API quota exceeded. Please check your billing and plan details at https://platform.openai.com/account/billing")
            raise Exception(f"Error generating therapeutic response: {error_msg}")
    
    async def track_emotion_progression(
        self,
        session_emotions: List[Dict]
    ) -> Dict:
        """
        Track emotion progression over a session
        
        Args:
            session_emotions: List of emotion analyses from a session
            
        Returns:
            Dictionary with progression analysis
        """
        if not session_emotions:
            return {"progression": "stable", "summary": "No emotion data available"}
        
        primary_emotions = [e.get("primary_emotion") for e in session_emotions]
        intensities = [e.get("intensity", 0.5) for e in session_emotions]
        
        # Simple progression analysis
        if len(intensities) > 1:
            if intensities[-1] < intensities[0] * 0.7:
                progression = "decreasing_intensity"
            elif intensities[-1] > intensities[0] * 1.3:
                progression = "increasing_intensity"
            else:
                progression = "stable"
        else:
            progression = "stable"
        
        return {
            "progression": progression,
            "initial_emotion": primary_emotions[0] if primary_emotions else "unknown",
            "current_emotion": primary_emotions[-1] if primary_emotions else "unknown",
            "intensity_change": intensities[-1] - intensities[0] if len(intensities) > 1 else 0,
            "summary": f"Emotion progression: {progression}"
        }

