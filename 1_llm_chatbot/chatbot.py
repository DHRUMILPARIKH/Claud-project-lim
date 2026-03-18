"""
POC 1 - Simple Q&A Chatbot using Claude (Anthropic SDK)
Demonstrates:
  - Conversation history (messages[])
  - System prompt with bookstore persona
  - Zero-shot and few-shot prompting
  - Streaming responses (token by token)
"""

import os
from dotenv import load_dotenv
import anthropic

# Load API key from .env
load_dotenv()
API_KEY = os.getenv("ANTHROPIC_API_KEY")
if not API_KEY:
    raise ValueError("ANTHROPIC_API_KEY not set. Add it to your .env file.")

client = anthropic.Anthropic(api_key=API_KEY)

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

MODEL = "claude-opus-4-6"

# ─── Conversation History ─────────────────────────────────────────────────────
messages: list[dict] = []


def stream_response(user_input: str) -> str:
    """
    Append user message, stream Claude's response token by token,
    then append the full assistant reply to history.
    Returns the complete assistant text.
    """
    messages.append({"role": "user", "content": user_input})

    full_response = ""

    print("\nAssistant: ", end="", flush=True)

    with client.messages.stream(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
    ) as stream:
        for text_chunk in stream.text_stream:
            print(text_chunk, end="", flush=True)
            full_response += text_chunk

    print()  # newline after streaming ends

    # Append assistant reply to history so the model remembers the conversation
    messages.append({"role": "assistant", "content": full_response})

    return full_response


def print_banner():
    print("=" * 60)
    print("  The Page Turner - AI Bookstore Assistant")
    print("  Powered by Claude (claude-opus-4-6)")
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
