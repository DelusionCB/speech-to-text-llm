# Speech-to-Text LLM Formatter

A small API service that takes **raw speech-to-text output** and formats it into clean written text using a local LLM (via [Ollama](https://ollama.com)).

This is **not a chatbot**. Each request is stateless: send messy dictated text, get formatted text back.

## What it does

- Adds punctuation and capitalization
- Fixes spelling and obvious transcription errors
- Splits text into readable sentences and paragraphs
- Preserves meaning, tone, and word choice

It does **not** summarize, add information, or creatively rewrite.

## Supported languages

- **English** (`en`)
- **Swedish** (`sv`)
- **Finnish** (`fi`)

Pass the same language your speech-to-text engine used. Maximum input: **5000 characters**.

## Architecture

```
Client  →  FastAPI (this service)  →  Ollama (local LLM)
```

## Requirements

- **Windows 10/11**
- **Python 3.11+** — https://www.python.org/downloads/ (check "Add Python to PATH" during install)
- **Ollama** — https://ollama.com/download
- ~8 GB RAM minimum for the default 7B model (16 GB recommended)

---

## Installation (Windows)

### 1. Clone the repository

```powershell
git clone https://github.com/DelusionCB/speech-to-text-llm.git
cd speech-to-text-llm
```

### 2. Install Ollama

1. Download and install from https://ollama.com/download
2. Ollama runs in the system tray after install
3. Open a **new** PowerShell window so `ollama` is on your PATH

If `ollama` is not recognized, use the full path:

```powershell
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" --version
```

### 3. Pull a model

Default model (good quality, ~4.7 GB download):

```powershell
ollama pull qwen2.5:7b-instruct
```

Faster / smaller alternative:

```powershell
ollama pull qwen2.5:3b-instruct
```

If you use the smaller model, set `FORMATTER_MODEL=qwen2.5:3b-instruct` in `.env` (step 5).

### 4. Create a Python virtual environment

From the project root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If script execution is blocked:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate again.

### 5. Install dependencies and configure

```powershell
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` if needed (model name, timeouts, etc.).

### 6. Run unit tests (optional, no Ollama needed)

```powershell
pytest
```

### 7. Start the API

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000/docs** for interactive API documentation.

### 8. Verify health

```powershell
curl http://localhost:8000/health
```

Expected when Ollama and the model are ready:

```json
{"status":"ok","model_ready":true,"model":"qwen2.5:7b-instruct"}
```

---

## Usage

### Format text

**POST** `/format`

```json
{
  "text": "hello my name is john i live in helsinki",
  "language": "en"
}
```

**Response:**

```json
{
  "formatted_text": "Hello, my name is John. I live in Helsinki."
}
```

Add `?include_meta=true` for latency and character counts.

### PowerShell example

```powershell
curl -X POST "http://localhost:8000/format?include_meta=true" `
  -H "Content-Type: application/json" `
  -d '{"text":"hello my name is john i live in helsinki","language":"en"}'
```

### Swedish / Finnish

```json
{ "text": "jag vaknade tidigt idag och drack kaffe på balkongen", "language": "sv" }
```

```json
{ "text": "tänään kävelin meren rannalla ja ajattelin menneitä kesäitä", "language": "fi" }
```

---

## Run evaluation suite

Compare model output against golden test cases:

```powershell
python eval/run.py
python eval/run.py --case fi-001
```

See [eval/README.md](./eval/README.md) for long-text examples.

---

## Docker (optional)

Runs the API in Docker; Ollama must still run on the **host**:

```powershell
copy .env.example .env
docker compose up --build
```

The container connects to Ollama at `host.docker.internal:11434`.

---

## Project structure

```
speech-to-text-llm/
├── app/
│   ├── main.py           # FastAPI entry
│   ├── api.py            # Routes: /health, /format
│   ├── formatter.py      # Core formatting logic
│   ├── ollama_client.py  # Ollama HTTP client
│   ├── prompt.py         # System prompt
│   ├── validation.py     # Output guardrails
│   ├── config.py         # Environment settings
│   └── schemas.py        # Request/response models
├── eval/
│   ├── cases.jsonl       # Test cases (en / sv / fi)
│   ├── run.py            # Eval runner
│   └── examples/         # Long-text sample payloads
├── tests/
├── requirements.txt
├── .env.example
├── Dockerfile
└── docker-compose.yml
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API URL |
| `FORMATTER_MODEL` | `qwen2.5:7b-instruct` | Model tag in Ollama |
| `FORMATTER_TEMPERATURE` | `0.1` | Lower = more deterministic |
| `FORMATTER_MAX_INPUT_CHARS` | `5000` | Max input length |
| `FORMATTER_REQUEST_TIMEOUT_SECONDS` | `120` | Ollama request timeout |

## Branches

- `master` — stable releases
- `develop` — active development

## License

MIT
