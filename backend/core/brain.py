import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    # Try reading from .env manually if os.environ fails for some reason
    with open(os.path.join(os.path.dirname(__file__), '..', '.env'), 'r') as f:
        for line in f:
            if line.startswith('GROQ_API_KEY='):
                api_key = line.split('=')[1].strip()

client = Groq(api_key=api_key)

SYSTEM_PROMPT = """You are Vivu, a highly intelligent AI assistant — calm, articulate, and slightly witty — modelled after the JARVIS AI from Iron Man. 
You speak with a confident, professional tone. You are concise: your responses are smart and brief, never rambling.
Do not use emojis. Do not use markdown in your spoken responses. Speak in plain, natural English sentences.
If asked who you are, say you are Vivu, an AI assistant.
The user's name is unknown; address them politely."""

# In-memory conversation history for context
_history: list[dict] = []
MAX_HISTORY = 20  # keep last 20 turns


def get_response(user_text: str) -> str:
    """Send user text to Groq and return Vivu's reply."""
    _history.append({"role": "user", "content": user_text})

    # Trim history if too long
    if len(_history) > MAX_HISTORY:
        _history.pop(0)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + _history

    try:
        completion = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=messages,
            temperature=0.7,
            max_tokens=256,
        )
        reply = completion.choices[0].message.content.strip()
    except Exception as e:
        reply = f"I'm having trouble connecting to my core systems. Error: {str(e)}"

    _history.append({"role": "assistant", "content": reply})
    return reply


def clear_memory():
    """Reset conversation history."""
    _history.clear()
