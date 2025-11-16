"""
Voice service for speech-to-text and text-to-speech
"""
import openai
import os
from typing import Optional
import tempfile
import aiofiles
from dotenv import load_dotenv

load_dotenv()


class VoiceService:
    """Handles voice input/output processing"""
    
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.whisper_model = None
        self._ready = False
        self._initialize()
    
    def _initialize(self):
        """Initialize voice service"""
        try:
            # Check if OpenAI API key is available
            if os.getenv("OPENAI_API_KEY"):
                self._ready = True
            else:
                print("Warning: OPENAI_API_KEY not found. Voice service may not work.")
        except Exception as e:
            print(f"Error initializing voice service: {e}")
    
    def is_ready(self) -> bool:
        """Check if service is ready"""
        return self._ready
    
    async def transcribe_audio(self, audio_file_path: str) -> str:
        """
        Transcribe audio file to text using OpenAI Whisper
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Transcribed text
        """
        try:
            with open(audio_file_path, "rb") as audio_file:
                transcript = self.openai_client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="en"
                )
                return transcript.text
        except Exception as e:
            raise Exception(f"Error transcribing audio: {str(e)}")
    
    async def text_to_speech(self, text: str, voice: str = "alloy") -> bytes:
        """
        Convert text to speech using OpenAI TTS
        
        Args:
            text: Text to convert
            voice: Voice to use (alloy, echo, fable, onyx, nova, shimmer)
            
        Returns:
            Audio data as bytes
        """
        try:
            response = self.openai_client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text
            )
            return response.content
        except Exception as e:
            raise Exception(f"Error generating speech: {str(e)}")
    
    async def save_audio_file(self, audio_data: bytes, file_extension: str = "mp3") -> str:
        """
        Save audio data to temporary file
        
        Args:
            audio_data: Audio data as bytes
            file_extension: File extension
            
        Returns:
            Path to saved file
        """
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_extension}") as tmp_file:
                tmp_file.write(audio_data)
                return tmp_file.name
        except Exception as e:
            raise Exception(f"Error saving audio file: {str(e)}")

