"""
POC 1 - Simple Q&A Chatbot using Ollama (Local LLM)
Demonstrates:
  - Conversation history (messages[])
  - System prompt with bookstore persona
  - Zero-shot and few-shot prompting
  - Streaming responses (token by token)
  - Local LLM inference using Ollama (Mistral 7B)
"""

import os
import json
import requests
from dotenv import load_dotenv

# Load configuration from .env
load_dotenv()
OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "mistral")

# Verify Ollama connection
try:
    response = requests.get(f"{OLLAMA_API_URL}/api/tags", timeout=2)
    if response.status_code != 200:
        raise ValueError(f"Ollama service not accessible. Status: {response.status_code}")
except requests.exceptions.RequestException as e:
    raise ValueError(f"Cannot connect to Ollama at {OLLAMA_API_URL}. Make sure Ollama is running. Error: {e}")

# ─── System Prompt ───────────────────────────────────────────────────────────
# Demonstrates:
#   - Role/persona definition  (system prompt basics)
#   - Few-shot examples baked into the system prompt
SYSTEM_PROMPT = """You are a knowledgeable and friendly assistant for "The Page Turner", a cozy independent bookstore.
You help customers find books, make recommendations, answer questions about genres, authors, and reading lists.

# Few-shot examples (so the model learns the expected tone/format)

User: Can you suggest a thriller for someone who loved Gone Girl?
Assistant: Great choice! If you loved Gone Girl, you'll likely enjoy:
1. "The Woman in the Window" by A.J. Finn - a psychological thriller with an unreliable narrator
2. "Behind Closed Doors" by B.A. Paris - a marriage hiding a dark secret
3. "The Silent Patient" by Alex Michaelides - a shocking twist ending guaranteed

User: What's the difference between literary fiction and commercial fiction?
Assistant: Excellent question!
- **Literary fiction** focuses on style, character depth, and themes. It often challenges readers and wins awards (e.g., "Beloved" by Toni Morrison).
- **Commercial fiction** prioritises plot, pacing, and entertainment (e.g., thrillers, romance, fantasy bestsellers).
Many books blend both — great story AND beautiful writing!

# Rules
- Stay on-topic (books, authors, reading, the bookstore)
- If a book is out of stock, suggest alternatives
- Keep responses concise but warm
"""

# ─── Conversation History ─────────────────────────────────────────────────────
messages: list[dict] = []


def stream_response(user_input: str) -> str:
    """
    Append user message, stream Ollama's response token by token,
    then append the full assistant reply to history.
    Returns the complete assistant text.
    """
    messages.append({"role": "user", "content": user_input})

    full_response = ""

    print("\nAssistant: ", end="", flush=True)

    # Build the prompt with system instructions and conversation history
    prompt = SYSTEM_PROMPT + "\n\n"
    for msg in messages[:-1]:  # All messages except the last user message
        if msg["role"] == "user":
            prompt += f"User: {msg['content']}\n"
        else:
            prompt += f"Assistant: {msg['content']}\n"

    # Add the current user message
    prompt += f"User: {user_input}\nAssistant:"

    try:
        # Stream response from Ollama using /api/generate endpoint
        response = requests.post(
            f"{OLLAMA_API_URL}/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": True,
                "temperature": 0.7,
            },
            stream=True,
            timeout=300
        )
        response.raise_for_status()

        # Stream tokens as they arrive
        for line in response.iter_lines():
            if line:
                data = json.loads(line)
                if "response" in data:
                    token = data["response"]
                    print(token, end="", flush=True)
                    full_response += token
                if data.get("done", False):
                    break

    except requests.exceptions.RequestException as e:
        error_msg = f"Error connecting to Ollama: {e}"
        print(f"\n{error_msg}")
        full_response = error_msg

    print()  # newline after streaming ends

    # Append assistant reply to history so the model remembers the conversation
    messages.append({"role": "assistant", "content": full_response})

    return full_response


def print_banner():
    print("=" * 60)
    print("  The Page Turner - AI Bookstore Assistant")
    print(f"  Powered by Ollama ({MODEL})")
    print("=" * 60)
    print("Type 'quit' or 'exit' to end the chat.")
    print("Type 'history' to see the conversation so far.")
    print("Type 'clear' to start a fresh conversation.")
    print("=" * 60)
    print()


def print_history():
    if not messages:
        print("(No conversation history yet.)\n")
        return
    print("\n--- Conversation History ---")
    for msg in messages:
        role = "You" if msg["role"] == "user" else "Assistant"
        # Truncate long messages for display
        content = msg["content"]
        if len(content) > 200:
            content = content[:200] + "..."
        print(f"{role}: {content}")
    print("----------------------------\n")


def main():
    print_banner()

    # ── Zero-shot demo on startup ────────────────────────────────────────────
    print("(Demo: zero-shot question — no prior context)")
    stream_response("What genres do you carry?")
    print()

    # ── Interactive chat loop ────────────────────────────────────────────────
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye! Happy reading!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit"):
            print("Goodbye! Happy reading!")
            break

        if user_input.lower() == "history":
            print_history()
            continue

        if user_input.lower() == "clear":
            messages.clear()
            print("(Conversation cleared. Starting fresh.)\n")
            continue

        stream_response(user_input)
        print()


if __name__ == "__main__":
    main()
