# Quick Start Guide

Get up and running in 5 minutes!

## Step 1: Get OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy it (you'll need it in step 3)

## Step 2: Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
echo "OPENAI_API_KEY=your_key_here" > .env
# Edit .env and paste your actual API key

# Start server
uvicorn main:app --reload
```

Backend will run on http://localhost:8000

## Step 3: Frontend Setup

Open a new terminal:

```bash
cd frontend
npm install
npm start
```

Frontend will open at http://localhost:3000

## Step 4: Use the Assistant

1. **Voice Input**: Click the microphone button and speak
2. **Text Input**: Type in the chat box
3. **Emotion Mode**: Toggle the switch for therapeutic conversations
4. **Style Learning**: The system learns automatically as you chat

## Testing the API

Visit http://localhost:8000/docs for interactive API documentation

## Troubleshooting

**"Module not found" errors**: Make sure you activated the virtual environment
**"OpenAI API error"**: Check your API key in `.env` file
**Microphone not working**: Grant browser permissions and use HTTPS or localhost

## Next Steps

- Read [SETUP.md](SETUP.md) for detailed setup
- Read [ARCHITECTURE.md](ARCHITECTURE.md) to understand the system
- Check [README.md](README.md) for feature overview

