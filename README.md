# Voice-Based AI Assistant for Physicians

A specialized voice-based AI assistant designed for physicians with two core capabilities:

1. **Personalized Writing Style Learning**: Learns how the user thinks and writes, adapting to their unique communication style
2. **Emotion Processing**: Processes emotions effectively to engage in therapeutic conversations about difficult emotions

## Features

- 🎤 **Voice Interaction**: Real-time speech-to-text and text-to-speech
- ✍️ **Style Learning**: Analyzes and learns from user's writing patterns
- 💬 **Emotion-Aware Conversations**: Therapeutic dialogue capabilities
- 📊 **Conversation History**: Tracks and learns from past interactions
- 🔒 **Privacy-Focused**: Local processing options available

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React with TypeScript
- **Voice**: OpenAI Whisper (STT), OpenAI TTS
- **AI**: OpenAI GPT-4 or compatible LLM
- **Database**: SQLite (development) / PostgreSQL (production)
- **Vector DB**: ChromaDB for writing style embeddings

## Setup

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

### Environment Variables

Create a `.env` file in the backend directory:

```
OPENAI_API_KEY=your_openai_api_key
DATABASE_URL=sqlite:///./physician_assistant.db
CHROMA_DB_PATH=./chroma_db
```

## Usage

1. Start the backend server
2. Start the frontend development server
3. Open the web interface
4. Click the microphone button to start voice interaction
5. The assistant will learn your writing style over time and engage in emotion-aware conversations

## Architecture

- `backend/`: FastAPI application with voice processing, AI integration, and database
- `frontend/`: React application with voice UI
- `models/`: AI models and embeddings for style learning
- `database/`: Database models and migrations

