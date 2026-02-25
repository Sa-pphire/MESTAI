 # ✨ Chidinma AI Assistant

> Your personal article summariser — warm, witty, and wickedly fast.

Chidinma AI is a Streamlit-powered assistant that summarises articles from URLs and PDF documents using OpenAI's GPT-4o-mini (or a local Ollama model). It logs every session in structured JSON and handles errors gracefully — no crashes, just friendly guidance.

---

## 🌐 Live Demo

👉 **[chidinma-ai.fly.dev](https://chidinma-ai.fly.dev)** _(replace with your actual Fly.io URL)_

---

## 🗂 Project Structure

```
chidinma-ai/
│
├── app.py                    # Streamlit entry point
├── requirements.txt
├── Dockerfile
├── fly.toml                  # Fly.io deployment config
├── .env.example
├── .gitignore
│
├── src/
│   ├── core/
│   │   ├── article_fetcher.py   # URL fetching & text extraction
│   │   ├── pdf_processor.py     # PDF reading & text extraction
│   │   └── summarizer.py        # LLM summarization logic
│   │
│   ├── utils/
│   │   ├── logger.py            # Structured JSON logging
│   │   └── llm_client.py        # LLM client factory (OpenAI / Ollama)
│   │
│   └── ui/
│       └── layout.py            # Streamlit UI components & pages
│
├── logs/
│   └── chidinma_ai.jsonl        # JSON log output (auto-created)
│
└── tests/
    └── __init__.py
```

---

## ⚡ Features

| Feature | Details |
|---|---|
| 🔗 URL Summarisation | Paste any article URL — Chidinma fetches and summarises it |
| 📄 PDF Summarisation | Upload a PDF — up to 100 pages / 60k characters processed |
| ✨ Personality | Summaries have warmth and a distinct voice — not robotic output |
| 📡 Streaming | Summaries appear word-by-word in real time |
| 🛡 Graceful errors | Every failure gives clear, actionable user guidance |
| 📋 JSON Logs | All events logged to `logs/chidinma_ai.jsonl` |
| 🗂 Session History | All summaries saved per session for easy review |
| 🔄 Model toggle | Switch between OpenAI and local Ollama in the sidebar |

---

## 🚀 Local Setup

### 1. Clone the repo

```bash
git clone https://github.com/your-username/chidinma-ai.git
cd chidinma-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-key-here
```

> **Using Ollama instead?** Install [Ollama](https://ollama.com), pull `llama3.2`, and select "Ollama (Local)" in the sidebar. No API key needed.

### 5. Run the app

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**.

---

## 🐳 Docker

```bash
docker build -t chidinma-ai .
docker run -p 8501:8501 -e OPENAI_API_KEY=sk-your-key chidinma-ai
```

---

## ☁️ Deploying to Fly.io

### Prerequisites

- [Fly.io account](https://fly.io)
- [flyctl CLI](https://fly.io/docs/hands-on/install-flyctl/)

### Steps

```bash
# 1. Authenticate
flyctl auth login

# 2. Create the app (first time only)
flyctl launch --name chidinma-ai --no-deploy

# 3. Set your OpenAI API key as a secret
flyctl secrets set OPENAI_API_KEY=sk-your-key-here

# 4. Deploy
flyctl deploy

# 5. Open in browser
flyctl open
```

> **Updates:** Just run `flyctl deploy` again after any code changes.

---

## 📋 JSON Log Format

Logs are written to `logs/chidinma_ai.jsonl`. Each line is a valid JSON object:

```json
{"timestamp": "2024-02-25T10:30:00+00:00", "level": "INFO", "type": "url_fetch_success", "url": "https://...", "content_length": 12345, "metadata": {"session_id": "abc123..."}}
{"timestamp": "2024-02-25T10:30:02+00:00", "level": "INFO", "type": "summarization_complete", "source": "article", "model": "gpt-4o-mini", "response_time_seconds": 2.1, "tokens_used": 843, "metadata": {"session_id": "abc123..."}}
```

**Event types logged:**
- `url_fetch_started` / `url_fetch_success` / `url_fetch_failed`
- `pdf_upload_started` / `pdf_extraction_success` / `pdf_extraction_failed`
- `summarization_complete` / `summarization_streamed`
- `invalid_url` / `summarization_stream_error`

---

## 🛡 Error Handling

Chidinma handles errors gracefully — users always see friendly guidance, never stack traces:

| Scenario | User message |
|---|---|
| Invalid URL format | Clear prompt to fix the URL |
| Site blocks access (403) | Suggests copy-paste alternative |
| Page not found (404) | Asks to check the URL |
| Timeout | Suggests retry or copy-paste |
| Scanned/image PDF | Explains OCR limitation |
| Password-protected PDF | Asks for a different file |
| Invalid API key | Points to .env configuration |
| Rate limit hit | Asks to wait and retry |

---

## 🧠 Design Principles

- **SOLID** — each class has one responsibility (fetching, PDF parsing, summarising, logging, UI)
- **DRY** — shared logic lives in `utils/`, no repeated LLM client setup
- **Fail gracefully** — every external call is wrapped; errors return user-friendly strings

---

## 🤝 Contributing

PRs welcome! Please keep the SOLID/DRY structure and add error handling for any new external calls.

---

## 📜 License

MIT — built with 💜 by Chidinma.
