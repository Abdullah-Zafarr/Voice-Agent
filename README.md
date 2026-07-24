# 🎤 Real-Time Voice AI Agent

A real-time voice assistant that **listens**, **thinks**, and **speaks back** — powered by Groq Whisper (ASR), LLaMA 3.3 (LLM), and ElevenLabs (TTS).

---

## ✨ Features

| Feature | Detail |
|---|---|
| 🎙️ Speech-to-Text | Groq-hosted Whisper Large v3 — fastest Whisper inference available |
| 🧠 AI Agent | LLaMA 3.3 70B via Groq — ultra-low latency with tool-calling support |
| 🔊 Text-to-Speech | ElevenLabs Turbo v2 — natural, streaming voice synthesis |
| 🛠️ Tools | Built-in: current time, math calculator |
| 💬 Conversation Memory | Multi-turn context across the entire session |
| 🖥️ Two Interfaces | CLI push-to-talk **and** Streamlit web UI |

---

## 🗂️ Project Structure

```
voice-agent/
├── main.py          # CLI push-to-talk loop
├── app.py           # Streamlit web UI
├── config.py        # Environment variable loader
├── requirements.txt
├── .env.example     # API key template
└── src/
    ├── audio.py     # Mic recording + audio playback
    ├── asr.py       # Groq Whisper transcription
    ├── agent.py     # LLM agent with tool-calling loop
    ├── tts.py       # ElevenLabs TTS
    └── tools.py     # Tool definitions (time, calculator)
```

---

## 🚀 Quick Start

### 1. Clone & install

```bash
git clone https://github.com/your-username/voice-agent.git
cd voice-agent
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
cp .env.example .env
# Edit .env with your real keys
```

| Key | Where to get it |
|---|---|
| `GROQ_API_KEY` | [console.groq.com/keys](https://console.groq.com/keys) — Free tier available |
| `ELEVENLABS_API_KEY` | [elevenlabs.io/app/settings/api-keys](https://elevenlabs.io/app/settings/api-keys) — Free tier: 10k chars/month |
| `ELEVENLABS_VOICE_ID` | [elevenlabs.io/app/voice-lab](https://elevenlabs.io/app/voice-lab) — Default is "Rachel" |

### 3. Run the CLI agent (push-to-talk)

```bash
python main.py
```

Press **ENTER** → speak → hear the reply. Type `q` to quit.

### 4. Run the Streamlit web UI

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🧪 Example Interactions

| You say | Agent does |
|---|---|
| *"What time is it?"* | Calls `get_current_time()` tool → speaks the time |
| *"What is 25 times 48?"* | Calls `calculate(25*48)` → speaks "1200" |
| *"Tell me a fun fact about space"* | Replies directly from LLM knowledge |
| *"Summarise what we talked about"* | Uses full conversation history |

---

## 🏗️ Architecture

```
🎤 Mic  →  📝 Whisper (Groq)  →  🧠 LLaMA 3.3 (Groq)  →  🔊 ElevenLabs  →  🔈 Speaker
                                        ↕
                               🛠️ Tools (time, calc)
```

---

## 🛠️ Tech Stack

- **ASR**: [Groq Whisper Large v3](https://groq.com)
- **LLM**: [LLaMA 3.3 70B Versatile](https://groq.com) via Groq
- **TTS**: [ElevenLabs Turbo v2](https://elevenlabs.io)
- **Audio**: `sounddevice` + `scipy`
- **UI**: `streamlit`
- **Language**: Python 3.11+

---

## 📜 License

MIT
