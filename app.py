"""
app.py — Streamlit Web UI for the Real-Time Voice AI Agent.
Brings back the original purple gradient layout, centered composition, settings sidebar, and details.
"""

import os
import sys
import tempfile
import base64
import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))

# ─── Page Config ────────────────────────────────────────────
st.set_page_config(
    page_title="Voice Assistant",
    page_icon=None,
    layout="centered",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Carbon Neutral Deep Dark Theme */
.stApp {
    background: #09090b;
    min-height: 100vh;
}

/* Header */
.hero-header {
    text-align: center;
    padding: 2.5rem 0 1.25rem 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    margin-bottom: 2rem;
}
.hero-title {
    font-size: 3.0rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.03em !important;
    color: #fafafa !important;
    margin: 0 !important;
}
.hero-sub {
    color: #71717a;
    font-size: 0.9rem;
    margin-top: 0.4rem;
    letter-spacing: -0.01em;
}

/* Chat container */
.chat-container {
    max-height: 480px;
    overflow-y: auto;
    padding: 1rem 0;
    margin-bottom: 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
}

/* Outlined message bubbles */
.message-user {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.07);
    color: #f4f4f5;
    border-radius: 6px;
    padding: 0.75rem 1rem;
    margin: 0.3rem 0 0.3rem 15%;
    font-size: 0.92rem;
    line-height: 1.5;
}

.message-agent {
    background: rgba(255, 255, 255, 0.01);
    border: 1px solid rgba(255, 255, 255, 0.03);
    color: #e4e4e7;
    border-radius: 6px;
    padding: 0.75rem 1rem;
    margin: 0.3rem 15% 0.3rem 0;
    font-size: 0.92rem;
    line-height: 1.5;
}

.role-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 0.3rem;
    color: #71717a;
}



/* Minimal outline buttons */
.stButton > button {
    background: #18181b !important;
    color: #fafafa !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    border-radius: 5px !important;
    font-weight: 500;
    font-size: 0.9rem;
    padding: 0.55rem 1.8rem;
    width: 100%;
    cursor: pointer;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    background: #27272a !important;
    border-color: rgba(255, 255, 255, 0.25) !important;
    transform: none !important;
    box-shadow: none !important;
}

/* Status Badges */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.25rem 0.75rem;
    border-radius: 3px;
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 500;
    margin-bottom: 1.5rem;
}
.status-ready { 
    background: rgba(255, 255, 255, 0.02); 
    color: #d4d4d8; 
    border: 1px solid rgba(255, 255, 255, 0.06); 
}
.status-ready::before {
    content: "";
    display: inline-block;
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #52525b;
}

.status-recording { 
    background: rgba(239, 68, 68, 0.06); 
    color: #ef4444; 
    border: 1px solid rgba(239, 68, 68, 0.15); 
}
.status-recording::before {
    content: "";
    display: inline-block;
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #ef4444;
    animation: flash 1s infinite alternate;
}

.status-thinking { 
    background: rgba(255, 255, 255, 0.03); 
    color: #a1a1aa; 
    border: 1px solid rgba(255, 255, 255, 0.08); 
}
.status-thinking::before {
    content: "";
    display: inline-block;
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #a1a1aa;
    animation: pulse 1s infinite alternate;
}

.status-speaking { 
    background: rgba(255, 255, 255, 0.03); 
    color: #fafafa; 
    border: 1px solid rgba(255, 255, 255, 0.1); 
}
.status-speaking::before {
    content: "";
    display: inline-block;
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #fafafa;
    animation: pulse 1.2s infinite alternate;
}

@keyframes flash {
    0% { opacity: 0.3; }
    100% { opacity: 1; }
}

@keyframes pulse {
    0% { transform: scale(0.9); opacity: 0.5; }
    100% { transform: scale(1.1); opacity: 1; }
}

/* Audio player */
audio { 
    width: 100%; 
    border-radius: 4px; 
    margin-top: 0.5rem; 
    filter: invert(0.9) hue-rotate(180deg);
    opacity: 0.65;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #09090b !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
}

/* Soundwave visualizer */
.soundwave-container {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 4px;
    height: 24px;
    margin-top: 0.2rem;
    margin-bottom: 0.8rem;
}
.soundwave-bar {
    width: 3px;
    height: 100%;
    background-color: #ef4444;
    border-radius: 2px;
    animation: soundwave-bounce 0.8s ease-in-out infinite alternate;
}
.soundwave-bar:nth-child(1) { animation-delay: 0.1s; }
.soundwave-bar:nth-child(2) { animation-delay: 0.3s; }
.soundwave-bar:nth-child(3) { animation-delay: 0.5s; }
.soundwave-bar:nth-child(4) { animation-delay: 0.2s; }
.soundwave-bar:nth-child(5) { animation-delay: 0.4s; }

.soundwave-speaking .soundwave-bar {
    background-color: #d4d4d8;
}

@keyframes soundwave-bounce {
    0% { transform: scaleY(0.2); }
    100% { transform: scaleY(1.0); }
}

/* Tech logo lineup in sidebar */
.tech-logos-container {
    display: flex;
    flex-direction: column;
    gap: 1.1rem;
    margin-top: 1.8rem;
    padding: 0.5rem 0;
}
.logo-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    font-size: 0.85rem;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    color: #a1a1aa !important;
    opacity: 0.8;
    transition: opacity 0.2s ease, transform 0.2s ease, color 0.15s ease;
}
.logo-item:hover {
    color: #fafafa !important;
    opacity: 1;
    transform: translateX(3px);
}

.logo-groq svg {
    color: #f55536 !important;
}
.logo-elevenlabs svg {
    color: #e4af3a !important;
}
.logo-deepgram svg {
    color: #00f2fe !important;
}
.logo-streamlit svg {
    color: #ff4b4b !important;
}

.logo-item svg {
    width: 17px;
    height: 17px;
}
</style>
""", unsafe_allow_html=True)

# ─── Session State Init ──────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []          # [{role, text}]
if "agent_history" not in st.session_state:
    st.session_state.agent_history = []    # For LLM context
if "status" not in st.session_state:
    st.session_state.status = "ready"
if "last_audio" not in st.session_state:
    st.session_state.error = None
    st.session_state.last_audio = None
if "connected" not in st.session_state:
    st.session_state.connected = False
if "pending_playback" not in st.session_state:
    st.session_state.pending_playback = False
if "silence_threshold" not in st.session_state:
    st.session_state.silence_threshold = None


# ─── Sidebar ────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Settings")
    st.markdown("---")

    tts_provider = st.selectbox(
        "Voice Provider",
        options=["ElevenLabs", "Deepgram", "Edge TTS"],
        index=0,
        help="ElevenLabs is natural; Deepgram is fast. Edge TTS is completely free. Fallback chains run automatically."
    )

    tts_enabled = st.toggle("Enable Voice Reply", value=True)

    st.markdown("---")
    if st.button("Clear Chat"):
        st.session_state.history = []
        st.session_state.agent_history = []
        st.session_state.last_audio = None
        st.rerun()

    st.markdown("---")
    st.markdown("""
<div class="tech-logos-container">
    <div class="logo-item logo-groq" title="Groq AI Integration">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>
        <span>GROQ</span>
    </div>
    <div class="logo-item logo-elevenlabs" title="ElevenLabs Voice Synthesis">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v20M17 5v14M22 9v6M7 8v8M2 10v4"/></svg>
        <span>ELEVENLABS</span>
    </div>
    <div class="logo-item logo-deepgram" title="Deepgram Speech-to-Text & Voice">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><circle cx="19" cy="5" r="3"/><circle cx="5" cy="19" r="3"/><circle cx="5" cy="5" r="3"/><circle cx="19" cy="19" r="3"/><line x1="7.12" y1="7.12" x2="16.88" y2="16.88"/><line x1="16.88" y1="7.12" x2="7.12" y2="16.88"/></svg>
        <span>DEEPGRAM</span>
    </div>
    <div class="logo-item logo-streamlit" title="Streamlit UI System">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 22 22 22 12 2"/></svg>
        <span>STREAMLIT</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ─── Header ─────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <h1 class="hero-title">Voice Assistant</h1>
    <p class="hero-sub">Speak naturally — Groq Whisper · LLaMA 3.3 · ElevenLabs / Deepgram / Edge</p>
</div>
""", unsafe_allow_html=True)


# ─── Error Message Display ───────────────────────────────────
if st.session_state.get("error"):
    st.error(st.session_state.error)
    st.session_state.error = None

# ─── Status Badge ────────────────────────────────────────────
status_map = {
    "ready":     ("Ready", "status-ready"),
    "recording": ("Recording", "status-recording"),
    "thinking":  ("Thinking", "status-thinking"),
    "speaking":  ("Speaking", "status-speaking"),
}
label, css = status_map.get(st.session_state.status, ("Ready", "status-ready"))

st.markdown(f'<div style="text-align: center; margin-top: 0.5rem;"><span class="status-badge {css}">{label}</span></div>', unsafe_allow_html=True)

# Render soundwave dynamic frequency animation when either recording or speaking status is set
if st.session_state.status in ["recording", "speaking"]:
    wave_class = "soundwave-speaking" if st.session_state.status == "speaking" else ""
    st.markdown(f"""
    <div class="soundwave-container {wave_class}">
        <div class="soundwave-bar"></div>
        <div class="soundwave-bar"></div>
        <div class="soundwave-bar"></div>
        <div class="soundwave-bar"></div>
        <div class="soundwave-bar"></div>
    </div>
    """, unsafe_allow_html=True)
else:
    # Empty block element to protect page from jarring layout jumps
    st.markdown('<div style="height: 36px;"></div>', unsafe_allow_html=True)


# ─── Chat History ────────────────────────────────────────────
for msg in st.session_state.history:
    if msg["role"] == "user":
        st.markdown(
            f'<div class="message-user"><div class="role-label">You</div>{msg["text"]}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="message-agent"><div class="role-label">Agent</div>{msg["text"]}</div>',
            unsafe_allow_html=True,
        )
st.markdown("</div>", unsafe_allow_html=True)


# ─── Audio Playback ──────────────────────────────────────────
if st.session_state.last_audio:
    # Only autoplay in browser if not running in the automated connected loop (to prevent double-voice echo on localhost)
    should_autoplay = not st.session_state.connected
    mime_type = "audio/wav" if st.session_state.last_audio.startswith(b"RIFF") else "audio/mp3"
    st.audio(st.session_state.last_audio, format=mime_type, autoplay=should_autoplay)


# ─── Record Button & Connection Control ─────────────────────────
from config import GROQ_API_KEY, ELEVENLABS_API_KEY, DEEPGRAM_API_KEY

has_tts_key = ELEVENLABS_API_KEY or DEEPGRAM_API_KEY or (tts_provider == "Edge TTS")

if not GROQ_API_KEY:
    st.error("**Missing Groq API Key!** Please define `GROQ_API_KEY` in the `.env` file.")
elif not has_tts_key:
    st.error("**Missing TTS API Key!** To use ElevenLabs or Deepgram, configure their keys in `.env` (or select 'Edge TTS' in settings).")
else:
    # Single Connect / Disconnect button
    if not st.session_state.connected:
        if st.button("Connect", use_container_width=True):
            st.session_state.connected = True
            st.session_state.status = "recording"
            st.session_state.pending_playback = False
            st.rerun()
    else:
        if st.button("Disconnect", use_container_width=True, type="primary"):
            st.session_state.connected = False
            st.session_state.status = "ready"
            st.session_state.pending_playback = False
            st.session_state.last_audio = None
            st.rerun()

    # Render Text input only if not connected
    if not st.session_state.connected:
        st.markdown("---")
        typed_text = st.text_input("Or type your message here", key="typed_input")
        if typed_text:
            from src.agent import ask_agent
            from src.tts import speak

            st.session_state.history.append({"role": "user", "text": typed_text})
            reply, st.session_state.agent_history = ask_agent(typed_text, st.session_state.agent_history)
            st.session_state.history.append({"role": "agent", "text": reply})

            if tts_enabled:
                try:
                    audio_bytes, used_provider = speak(reply, provider=tts_provider.lower())
                    st.session_state.last_audio = audio_bytes
                except Exception as e:
                    st.session_state.error = f"Speech synthesis error: {e}"
            else:
                st.session_state.last_audio = None
            st.rerun()

    # ─── Continuous Voice Loop Handling ───
    if st.session_state.connected:
        # State A: Pending Playback of the last generated response
        if st.session_state.pending_playback:
            st.session_state.pending_playback = False
            
            # Play locally via sound device as well to block python from recording during speaking
            if st.session_state.last_audio:
                from src.audio import play_audio
                play_audio(st.session_state.last_audio)

            st.session_state.status = "recording"
            st.rerun()
            
        # State B: Recording next turn
        elif st.session_state.status == "recording":
            from src.audio import record_until_silence
            from src.asr import transcribe
            from src.agent import ask_agent
            from src.tts import speak
            import os

            # 1. Listen and detect silence (using 0.8s word gap limit for lower delay, and caching thresholds)
            audio_path, threshold = record_until_silence(
                silence_duration_limit=0.8,
                silence_threshold=st.session_state.get("silence_threshold")
            )
            st.session_state.silence_threshold = threshold
            
            # 2. Transcribe
            st.session_state.status = "thinking"
            transcript = transcribe(audio_path)
            try:
                os.unlink(audio_path)
            except OSError:
                pass

            if not transcript:
                # No speech detected, keep listening
                st.session_state.status = "recording"
                st.rerun()
            else:
                # Speech detected & transcribed
                st.session_state.history.append({"role": "user", "text": transcript})
                
                # 3. Ask Agent
                reply, st.session_state.agent_history = ask_agent(
                    transcript, st.session_state.agent_history
                )
                st.session_state.history.append({"role": "agent", "text": reply})

                # 4. Synthesize reply (TTS)
                if tts_enabled:
                    st.session_state.status = "speaking"
                    try:
                        audio_bytes, used_provider = speak(reply, provider=tts_provider.lower())
                        st.session_state.last_audio = audio_bytes
                        st.session_state.pending_playback = True
                    except Exception as e:
                        st.session_state.error = f"Speech synthesis error: {e}"
                        st.session_state.status = "recording"
                else:
                    st.session_state.last_audio = None
                    st.session_state.status = "recording"
                    
                st.rerun()
