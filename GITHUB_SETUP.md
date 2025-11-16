# GitHub Setup Guide

Follow these steps to upload your project to GitHub:

## Step 1: Create a GitHub Repository

1. Go to https://github.com/new
2. Create a new repository (e.g., "physician-ai-assistant")
3. **DO NOT** initialize with README, .gitignore, or license (we already have these)
4. Click "Create repository"

## Step 2: Initialize Git and Push

Run these commands in your terminal:

```bash
cd "/Users/fangning/Desktop/AI fellow"

# Initialize git repository
git init

# Add all files (respecting .gitignore)
git add .

# Create initial commit
git commit -m "Initial commit: Voice-based AI assistant for physicians"

# Add your GitHub repository as remote (replace YOUR_USERNAME and REPO_NAME)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

## Step 3: Share with Collaborator

1. Go to your repository on GitHub
2. Click "Settings" → "Collaborators"
3. Click "Add people"
4. Enter your collaborator's GitHub username or email
5. They'll receive an invitation to collaborate

## Important Notes

- **Never commit `.env` files** - They contain your API keys!
- The `.gitignore` file is already set up to exclude:
  - `.env` files
  - `node_modules/`
  - `venv/`
  - `chroma_db/`
  - Database files
  - Build artifacts

## For Your Collaborator

When your collaborator clones the repo, they need to:

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/REPO_NAME.git
   cd REPO_NAME
   ```

2. Set up backend:
   ```bash
   cd backend
   cp .env.example .env
   # Edit .env and add their OPENAI_API_KEY
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. Set up frontend:
   ```bash
   cd frontend
   npm install
   ```

4. Start both servers (see README.md or QUICKSTART.md)

