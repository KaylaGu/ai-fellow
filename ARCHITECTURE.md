# Architecture Overview

## System Architecture

The Physician AI Assistant is built with a modern, scalable architecture:

```
┌─────────────────┐
│   React Frontend │
│   (TypeScript)   │
└────────┬────────┘
         │ HTTP/WebSocket
         │
┌────────▼────────┐
│  FastAPI Backend │
│    (Python)      │
└────────┬────────┘
         │
    ┌────┴────┬──────────┬──────────────┐
    │         │          │              │
┌───▼───┐ ┌──▼───┐ ┌────▼────┐ ┌───────▼────┐
│ SQLite│ │Chroma│ │ OpenAI  │ │  Services  │
│  DB   │ │  DB  │ │   API   │ │            │
└───────┘ └──────┘ └─────────┘ └────────────┘
```

## Core Components

### Backend Services

1. **VoiceService** (`services/voice_service.py`)
   - Handles speech-to-text using OpenAI Whisper
   - Handles text-to-speech using OpenAI TTS
   - Manages audio file processing

2. **AIService** (`services/ai_service.py`)
   - Interfaces with OpenAI GPT-4
   - Generates contextual responses
   - Integrates style guidance and emotion context

3. **StyleLearner** (`services/style_learner.py`)
   - Uses ChromaDB for vector storage of writing samples
   - Uses sentence transformers for embeddings
   - Analyzes writing patterns (vocabulary, tone, sentence structure)
   - Generates style guidance for AI responses

4. **EmotionProcessor** (`services/emotion_processor.py`)
   - Analyzes emotions in text using GPT-4
   - Generates therapeutic responses
   - Tracks emotion progression over sessions

### Database Models

1. **User** - Stores physician information
2. **Conversation** - Stores chat history with emotion scores
3. **WritingSample** - Stores user's writing for style learning
4. **StylePattern** - Stores learned style patterns
5. **EmotionSession** - Stores emotion processing sessions

### Frontend Components

1. **App.tsx** - Main application component
2. **VoiceInterface** - Voice input/output UI
3. **ChatInterface** - Text chat UI
4. **EmotionModeToggle** - Toggle between modes
5. **StyleAnalysis** - Display learned style patterns

## Data Flow

### Voice Interaction Flow

```
User speaks → Browser MediaRecorder → Audio Blob → 
POST /api/voice/transcribe → OpenAI Whisper → 
Text → POST /api/chat → AI Response → 
POST /api/voice/synthesize → Audio → Play to user
```

### Chat Flow

```
User message → POST /api/chat → 
  ├─ Emotion Analysis (if emotion mode)
  ├─ Style Guidance Generation
  ├─ AI Response Generation
  └─ Style Learning (save sample)
```

### Style Learning Flow

```
User message → StyleLearner.add_writing_sample() →
  ├─ Generate embedding (sentence transformer)
  ├─ Store in ChromaDB
  └─ Analyze patterns → Generate style guidance
```

## Key Features Implementation

### 1. Writing Style Learning

- **Embedding Generation**: Uses `sentence-transformers/all-MiniLM-L6-v2`
- **Vector Storage**: ChromaDB for similarity search
- **Pattern Analysis**:
  - Vocabulary frequency
  - Sentence length
  - Tone detection
  - Common phrases
  - Punctuation style
- **Style Guidance**: Generated dynamically and passed to AI

### 2. Emotion Processing

- **Emotion Detection**: GPT-4 with structured JSON output
- **Emotion Categories**: joy, sadness, anger, fear, anxiety, stress, frustration, contentment, confusion, hope
- **Therapeutic Approach**: Context-aware responses based on emotion analysis
- **Session Tracking**: Monitors emotion progression

## API Endpoints

### Voice
- `POST /api/voice/transcribe` - Convert audio to text
- `POST /api/voice/synthesize` - Convert text to speech

### Chat
- `POST /api/chat` - Main chat endpoint
- `GET /api/conversations` - Get conversation history

### Style Learning
- `GET /api/style/analyze` - Analyze writing style
- `POST /api/style/add-sample` - Add writing sample

### Emotion
- `POST /api/emotion/analyze` - Analyze emotions in text

### WebSocket
- `WS /api/ws` - Real-time communication

## Security Considerations

- API keys stored in environment variables
- CORS configured for frontend origins
- User authentication can be added (currently single-user)
- Data stored locally (SQLite, ChromaDB)

## Scalability

- Can be extended to support multiple users
- Database can be migrated to PostgreSQL
- Vector DB can be scaled with ChromaDB clustering
- Can add Redis for caching
- Can add message queue for async processing

## Future Enhancements

1. User authentication and multi-user support
2. Fine-tuning LLM on user's writing style
3. Advanced emotion tracking and visualization
4. Integration with EMR systems
5. Voice cloning for personalized TTS
6. Mobile app support
7. Offline mode with local LLM

