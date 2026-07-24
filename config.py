"""
config.py — Centralised configuration for the Voice AI Agent.
All settings are loaded from environment variables (via .env).
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ─── API Keys ───────────────────────────────────────────────
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_VOICE_ID: str = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
DEEPGRAM_API_KEY: str = os.getenv("DEEPGRAM_API_KEY", "")
DEEPGRAM_VOICE: str = os.getenv("DEEPGRAM_VOICE", "aura-asteria-en")

# ─── ASR Settings ───────────────────────────────────────────
WHISPER_MODEL: str = "whisper-large-v3"  # Groq-hosted Whisper

# ─── LLM Settings ───────────────────────────────────────────
LLM_MODEL: str = "llama-3.3-70b-versatile"
SYSTEM_PROMPT: str = (
    "You are a helpful, concise, and friendly voice assistant. "
    "Keep your answers short and conversational — ideally 1-3 sentences — "
    "because your responses will be spoken aloud. "
    "Use native tool calling if relevant, but NEVER write out tool call tags "
    "like `<function>` or `</function>` yourself."
)
MAX_HISTORY_TURNS: int = 10  # Number of user+assistant turn pairs to keep

# ─── Audio Recording Settings ───────────────────────────────
SAMPLE_RATE: int = 16_000   # Hz — Whisper works best at 16 kHz
CHANNELS: int = 1            # Mono
RECORD_DTYPE: str = "int16"  # PCM-16 for WAV

# ─── Validation ─────────────────────────────────────────────
def validate_keys() -> None:
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if not ELEVENLABS_API_KEY and not DEEPGRAM_API_KEY:
        missing.append("At least one TTS API Key (ELEVENLABS_API_KEY or DEEPGRAM_API_KEY)")
    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Please configure your .env file with your API keys."
        )
