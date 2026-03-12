# Desktop AI Surveillance Agent

Desktop AI Surveillance Agent is a smart, floating AI assistant that sits on your desktop, captures your screen, and provides real-time help, error detection, and long-term memory.

> [!CAUTION]
> **UNDER DEVELOPMENT**: This project is currently in active development. Features may change and stability is not guaranteed.

## 🏗 Minimal Architecture

- **UI (`chat_window.py`)**: A floating, transparent `customtkinter` window that stays on top.
- **AI Engine (`gemini_client.py`)**: Multi-modal pipeline using Google Gemini 2.0 (Vision) with Groq (Llama 3) fallback via OCR.
- **Memory (`memory/engine.py`)**: Persistent RAG (Retrieval Augmented Generation) using ChromaDB to remember past fixes and conversations.
- **Monitor (`monitor/`)**: Background threads that watch specific windows for errors using pixel diffing and local OCR.
- **Capture (`screen_capture.py`)**: High-performance screen and window region grabbing.

## 🚀 Getting Started

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Setup API Keys**:
   - Copy `config.example.py` to `config.py`.
   - Add your [Gemini API Key](https://aistudio.google.com/app/apikey) and [Groq API Key](https://console.groq.com/keys).
3. **Run the Agent**:
   ```bash
   python chat_window.py
   ```

## 🔒 Security Note
`config.py` is ignored by Git to prevent leaking API keys. Always use `config.example.py` as a template.
