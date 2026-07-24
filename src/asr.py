"""
src/asr.py — Automatic Speech Recognition via Groq Whisper API.
"""

import os
from groq import Groq
from config import GROQ_API_KEY, WHISPER_MODEL


def transcribe(audio_path: str) -> str:
    """
    Transcribe a WAV audio file to text using Groq's Whisper endpoint.

    Args:
        audio_path: Path to the WAV file to transcribe.

    Returns:
        Transcribed text string, or empty string if nothing was detected.
    """
    client = Groq(api_key=GROQ_API_KEY)

    with open(audio_path, "rb") as audio_file:
        response = client.audio.transcriptions.create(
            model=WHISPER_MODEL,
            file=audio_file,
            response_format="text",
            language="en",
        )

    # `response` is a plain string when response_format="text"
    text = response.strip() if isinstance(response, str) else response.text.strip()

    # Filter out common Whisper hallucinations for silence
    hallucinations = {
        "you", "thank you", "thanks for watching", "thank you for watching",
        "you.", ".", "", " ",
    }
    if text.lower() in hallucinations:
        return ""

    return text
