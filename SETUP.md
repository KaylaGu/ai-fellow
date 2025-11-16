# Setup Guide

## Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher and npm
- OpenAI API key (for voice and AI features)

## Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Run the setup script:
```bash
chmod +x setup.sh
./setup.sh
```

Or manually:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Create a `.env` file:
```bash
cp .env.example .env
```

4. Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your_actual_api_key_here
```

5. Start the backend server:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create a `.env` file (optional, defaults to localhost:8000):
```
REACT_APP_API_URL=http://localhost:8000
```

4. Start the development server:
```bash
npm start
```

The frontend will be available at `http://localhost:3000`

## Usage

1. Open your browser to `http://localhost:3000`
2. Click the microphone button to start voice input (requires microphone permissions)
3. Or type messages in the chat interface
4. Toggle "Emotion Processing" mode for therapeutic conversations
5. The assistant will learn your writing style over time

## Features

### Voice Input
- Click the microphone button to start recording
- Speak your message
- Click stop to transcribe and send

### Style Learning
- The system automatically learns from your messages
- View your style analysis in the left panel
- Add manual writing samples via API: `POST /api/style/add-sample`

### Emotion Processing
- Toggle emotion mode for therapeutic conversations
- The system analyzes emotions and responds accordingly
- Emotion scores are displayed in chat messages

## API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Troubleshooting

### Microphone not working
- Check browser permissions for microphone access
- Ensure you're using HTTPS or localhost (required for getUserMedia)

### OpenAI API errors
- Verify your API key in the `.env` file
- Check your OpenAI account has sufficient credits

### Database errors
- The SQLite database is created automatically
- Delete `physician_assistant.db` to reset

### ChromaDB errors
- The vector database is created automatically in `chroma_db/`
- Delete the `chroma_db/` folder to reset style learning

