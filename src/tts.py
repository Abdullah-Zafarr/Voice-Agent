"""
src/tts.py — Text-to-Speech using ElevenLabs and Deepgram APIs.
Includes automatic fallback to Deepgram if ElevenLabs credits are exhausted or call fails.
"""

import requests
from config import ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID, DEEPGRAM_API_KEY, DEEPGRAM_VOICE


def speak_edge(text: str) -> bytes:
    """Generate audio via Microsoft Edge TTS (free, no API key)."""
    import asyncio
    import edge_tts
    from concurrent.futures import ThreadPoolExecutor

    voice = "en-US-EmmaMultilingualNeural"

    async def _async_speak():
        communicate = edge_tts.Communicate(text, voice)
        audio = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio += chunk["data"]
        return audio

    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(lambda: asyncio.run(_async_speak())).result()


def speak_elevenlabs(text: str) -> bytes:
    """Generate audio via ElevenLabs API."""
    if not ELEVENLABS_API_KEY:
        raise ValueError("ElevenLabs API key is not configured.")

    from elevenlabs.client import ElevenLabs
    from elevenlabs import VoiceSettings

    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    audio_generator = client.text_to_speech.convert(
        voice_id=ELEVENLABS_VOICE_ID,
        model_id="eleven_turbo_v2",
        text=text,
        voice_settings=VoiceSettings(
            stability=0.45,
            similarity_boost=0.80,
            style=0.20,
            use_speaker_boost=True,
        ),
        output_format="mp3_44100_128",
    )
    return b"".join(audio_generator)


def speak_deepgram(text: str) -> bytes:
    """Generate audio via Deepgram Aura API."""
    if not DEEPGRAM_API_KEY:
        raise ValueError("Deepgram API key is not configured.")

    url = f"https://api.deepgram.com/v1/speak?model={DEEPGRAM_VOICE}"
    headers = {
        "Authorization": f"Token {DEEPGRAM_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"text": text}

    response = requests.post(url, headers=headers, json=payload, timeout=10)
    if response.status_code != 200:
        raise RuntimeError(
            f"Deepgram TTS failed with code {response.status_code}: {response.text}"
        )
    return response.content


def speak(text: str, provider: str = "elevenlabs") -> tuple[bytes, str]:
    """
    Saves and plays audio from the configured TTS engines.
    If the requested engine fails, falls back automatically (ElevenLabs -> Deepgram -> Edge).

    Returns:
        (audio_bytes, used_provider_name)
    """
    provider = provider.lower()

    if "eleven" in provider:
        order = ["elevenlabs", "deepgram", "edge"]
    elif "deep" in provider:
        order = ["deepgram", "elevenlabs", "edge"]
    else:
        order = ["edge", "deepgram", "elevenlabs"]

    errors = []
    for prov in order:
        if prov == "elevenlabs":
            if not ELEVENLABS_API_KEY:
                errors.append("ElevenLabs API Key not configured")
                continue
            try:
                print("🔊 Attempting voice synthesis with ElevenLabs…")
                audio = speak_elevenlabs(text)
                return audio, "elevenlabs"
            except Exception as e:
                errors.append(f"ElevenLabs failed: {e}")
                print(f"⚠️ ElevenLabs TTS failed: {e}")

        elif prov == "deepgram":
            if not DEEPGRAM_API_KEY:
                errors.append("Deepgram API Key not configured")
                continue
            try:
                print("🔊 Attempting voice synthesis with Deepgram…")
                audio = speak_deepgram(text)
                return audio, "deepgram"
            except Exception as e:
                errors.append(f"Deepgram failed: {e}")
                print(f"⚠️ Deepgram TTS failed: {e}")

        elif prov == "edge":
            try:
                print("🔊 Attempting voice synthesis with Microsoft Edge TTS…")
                audio = speak_edge(text)
                return audio, "edge"
            except Exception as e:
                errors.append(f"Edge TTS failed: {e}")
                print(f"⚠️ Edge TTS failed: {e}")

    # If we get here, all providers failed
    raise RuntimeError("All TTS engines failed. Details: " + " | ".join(errors))
