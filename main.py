"""
main.py — CLI Push-to-Talk entry point for the Voice AI Agent.

Usage:
    python main.py

Controls:
    Press ENTER to start recording (default 5 seconds).
    Type 'q' then ENTER to quit.
    Type a number (e.g. '10') to set recording duration.
"""

import os
import sys

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(__file__))

from config import validate_keys
from src.audio import record_audio, play_audio
from src.asr import transcribe
from src.agent import ask_agent
from src.tts import speak

BANNER = """
╔══════════════════════════════════════════════════╗
║          🎤  Real-Time Voice AI Agent            ║
║  ─────────────────────────────────────────────  ║
║  Commands:                                       ║
║    ENTER       → Record 5 seconds and ask        ║
║    <number>    → Set recording duration (secs)   ║
║    'q'         → Quit                            ║
╚══════════════════════════════════════════════════╝
"""


def main() -> None:
    print(BANNER)

    try:
        validate_keys()
    except EnvironmentError as e:
        print(f"\n❌  Configuration Error:\n{e}\n")
        sys.exit(1)

    conversation_history: list[dict] = []
    duration = 5  # Default recording duration in seconds

    print("✅  Agent ready! Press ENTER to start speaking.\n")

    while True:
        try:
            cmd = input("⏎  [ENTER to record | <secs> | 'q' to quit]: ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋  Goodbye!")
            break

        if cmd == "q":
            print("\n👋  Goodbye!")
            break

        if cmd.isdigit():
            duration = int(cmd)
            print(f"   ⏱  Recording duration set to {duration}s.")
            continue

        # ── Step 1: Record audio ─────────────────────────────
        audio_path = record_audio(duration_s=duration)

        # ── Step 2: Transcribe ───────────────────────────────
        print("📝  Transcribing…")
        transcript = transcribe(audio_path)

        # Clean up the temporary audio file
        try:
            os.unlink(audio_path)
        except OSError:
            pass

        if not transcript:
            print("🔇  No speech detected. Please try again.\n")
            continue

        print(f"🗣  You: {transcript}")

        # ── Step 3: Agent reasoning ──────────────────────────
        print("🧠  Thinking…")
        try:
            reply, conversation_history = ask_agent(transcript, conversation_history)
        except Exception as e:
            print(f"❌  Agent error: {e}\n")
            continue

        print(f"🤖  Agent: {reply}\n")

        # ── Step 4: Text-to-Speech ───────────────────────────
        print("🔊  Speaking…")
        try:
            audio_bytes, _ = speak(reply)
            play_audio(audio_bytes)
        except Exception as e:
            print(f"⚠️  TTS error (printing response instead): {e}")

        print()  # Blank line for readability


if __name__ == "__main__":
    main()
