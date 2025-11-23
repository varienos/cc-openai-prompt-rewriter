# Project Setup & Deployment Guide

This document provides a comprehensive guide to setting up, testing, and deploying the OpenAI Prompt Rewriter hook.

## 1. Environment Setup

Run the following commands to set up your local development environment:

```bash
# Create a virtual environment
python3 -m venv .venv

# Activate the virtual environment
source .venv/bin/activate

# Install required dependencies
pip install -r requirements.txt
```

## 2. Configuration

### Hook Registration
Copy the example settings file to activate the hook:

```bash
cp .claude/settings.local.json.example .claude/settings.local.json
```

### API Key
The project requires an OpenAI API key. You can set this in a `.env` file or export it globally.

**Option A: .env file (Recommended for local dev)**
```bash
echo "OPENAI_API_KEY=sk-your-api-key-here" > .env
```

**Option B: Global export (zsh/bash)**
```bash
echo 'export OPENAI_API_KEY="sk-your-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

### Hook Permissions
Ensure the hook script is executable:

```bash
chmod +x .claude/hooks/cc-openai-prompt-rewriter.py
```

## 3. Testing

### Manual Verification
Test the script functionality by simulating a hook call:

```bash
# Ensure venv is active
source .venv/bin/activate

# Run with sample input
echo '{"prompt": "Please refactor this code."}' | python .claude/hooks/cc-openai-prompt-rewriter.py
```

### Automated Tests
Run the test suite (if available):

```bash
pytest
```

## 4. GitHub Repository Initialization

Follow these steps to push this project to a new GitHub repository:

```bash
# Initialize Git
git init

# Add all files
git add .

# Commit changes
git commit -m "Initial commit: Project setup with hooks and documentation"

# Rename branch to main
git branch -M main

# Add remote repository (Replace <URL> with your repo URL)
git remote add origin <YOUR_GITHUB_REPO_URL>

# Push to GitHub
git push -u origin main
```

## 5. Logging System

The application logs all interactions to `~/.claude/logs/`.
-   **Format**: JSONL (JSON Lines)
-   **Content**: Timestamp, Session ID, Input Prompt, Rewritten Prompt
-   **Privacy**: These logs are strictly local and are excluded from git via `.gitignore`.

## 6. Troubleshooting

-   **Error: OPENAI_API_KEY not found**: Ensure your `.env` file exists or the variable is exported in your shell.
-   **Permission Denied**: Run `chmod +x` on the hook script.
-   **Module Not Found**: Ensure you have activated the virtual environment (`source .venv/bin/activate`) before running the script.
