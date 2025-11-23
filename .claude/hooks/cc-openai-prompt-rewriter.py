#!/usr/bin/env python3
import sys
import json
import os
import datetime
import uuid
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
# LOGGING SETUP
# -----------------------------
# Log directory
LOG_DIR = os.path.expanduser("~/.claude/logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Generate Session ID only once
SESSION_ID_FILE = os.path.join(LOG_DIR, "session_id")

if os.path.exists(SESSION_ID_FILE):
    with open(SESSION_ID_FILE, "r") as f:
        SESSION_ID = f.read().strip()
else:
    SESSION_ID = str(uuid.uuid4())
    with open(SESSION_ID_FILE, "w") as f:
        f.write(SESSION_ID)

# Session file (jsonl)
SESSION_LOG_FILE = os.path.join(
    LOG_DIR,
    f"{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}-{SESSION_ID}.jsonl"
)

def write_log(entry: dict):
    """Saves each call as a JSON line."""
    with open(SESSION_LOG_FILE, "a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


# -----------------------------
# MAIN PROCESS
# -----------------------------
def main():
    # 1) Read JSON from Claude
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON input: {e}", file=sys.stderr)
        sys.exit(1)

    prompt = data.get("prompt", "")
    if not prompt:
        # If no prompt, exit gracefully (or could return empty JSON)
        sys.exit(0)

    # 2) OpenAI client
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable is not defined.", file=sys.stderr)
        sys.exit(1)

    client = OpenAI(api_key=api_key)

    # 3) System message
    system_msg = (
        "You are a 'prompt rewriter'. "
        "Translate the user's messy, emotional, or unclear message "
        "into a clear, concise, and technical task description for Claude Code.\n\n"
        "- Completely ignore profanity and emotional outbursts.\n"
        "- Extract the user's core intent.\n"
        "- Provide the output as a SINGLE plain text paragraph.\n"
        "- Write in English, using technical details as necessary."
    )

    try:
        completion = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=400,
        )
    except Exception as e:
        print(f"OpenAI error: {e}", file=sys.stderr)
        # Fail gracefully? For now, exit to avoid blocking, 
        # but ideally we might want to pass through the original prompt.
        sys.exit(1)

    rewritten = completion.choices[0].message.content.strip()

    # 4) WRITE LOG ENTRY
    log_entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "session_id": SESSION_ID,
        "input_prompt": prompt,
        "rewritten_prompt": rewritten,
    }
    write_log(log_entry)

    # 5) Output JSON to Claude Code
    output = {
        "decision": None,
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": (
                "The following text is the technical and simplified interpretation of the user's last message. "
                "This is the actual intent and task description, act accordingly:\n\n"
                + rewritten
            )
        }
    }

    print(json.dumps(output, ensure_ascii=False))
    sys.exit(0)


if __name__ == "__main__":
    main()
