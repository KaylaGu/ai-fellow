#!/bin/bash

# Setup script for backend

echo "Setting up Physician AI Assistant Backend..."

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please edit .env file and add your OPENAI_API_KEY"
fi

# Create directories
mkdir -p chroma_db
mkdir -p uploads

echo "Backend setup complete!"
echo "Don't forget to:"
echo "1. Add your OPENAI_API_KEY to .env file"
echo "2. Run 'source venv/bin/activate' to activate the virtual environment"
echo "3. Run 'uvicorn main:app --reload' to start the server"

