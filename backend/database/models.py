"""
Database models for the Physician AI Assistant
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()


class User(Base):
    """User model for storing physician information"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    specialty = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Conversation(Base):
    """Conversation history model"""
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)  # For multi-user support
    transcript = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    emotion_scores = Column(JSON, nullable=True)  # Store emotion analysis
    created_at = Column(DateTime, default=datetime.utcnow)


class WritingSample(Base):
    """User's writing samples for style learning"""
    __tablename__ = "writing_samples"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    content = Column(Text, nullable=False)
    source = Column(String, nullable=True)  # e.g., "conversation", "document", "note"
    created_at = Column(DateTime, default=datetime.utcnow)


class StylePattern(Base):
    """Learned style patterns"""
    __tablename__ = "style_patterns"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    pattern_type = Column(String, nullable=False)  # e.g., "vocabulary", "sentence_structure", "tone"
    pattern_data = Column(JSON, nullable=False)
    confidence = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class EmotionSession(Base):
    """Emotion processing sessions"""
    __tablename__ = "emotion_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    session_type = Column(String, nullable=False)  # e.g., "therapeutic", "reflection"
    initial_emotion = Column(String, nullable=True)
    final_emotion = Column(String, nullable=True)
    session_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Database setup
def get_database_url():
    """Get database URL from environment"""
    return os.getenv("DATABASE_URL", "sqlite:///./physician_assistant.db")


def init_db():
    """Initialize database"""
    database_url = get_database_url()
    engine = create_engine(database_url, connect_args={"check_same_thread": False} if "sqlite" in database_url else {})
    Base.metadata.create_all(bind=engine)
    return engine


def get_session():
    """Get database session"""
    engine = init_db()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()

