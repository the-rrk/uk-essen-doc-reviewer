# German Medical Dictation Pipeline

Transcribe German medical audio recordings and extract structured clinical summaries.

**Pipeline:** Audio file (WAV/MP3) → Whisper transcription → LLM extraction → Structured JSON

---

## Prerequisites

- [Docker](https://www.docker.com/products/docker-desktop/) installed and running
- An API key for your chosen LLM provider (e.g. OpenAI)
- For local (non-Docker) development: Python 3.11+, [uv](https://docs.astral.sh/uv/), and `ffmpeg`

---

## Quick Start (Docker)

### 1. Configure environment

```bash
cp .env.example .env
```

Open `.env` and fill in your API key and preferred model:

```env
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=sk-your-key-here
WHISPER_MODEL_SIZE=small
```

### 2. Build the image

```bash
docker build -t medical-dictation .
```

### 3. Run — CLI mode

Process an audio file and get structured JSON output:

```bash
# Linux / macOS
docker run --rm \
  --env-file .env \
  -v "$(pwd)/data:/data" \
  medical-dictation \
  medical-dictation --audio /data/recording_1.wav

# Windows (cmd)
docker run --rm --env-file .env -v "%cd%\data:/data" medical-dictation medical-dictation --audio /data/recording_1.wav

# Windows (PowerShell)
docker run --rm --env-file .env -v "${PWD}\data:/data" medical-dictation medical-dictation --audio /data/recording_1.wav
```

> **Note:** Place your audio files in a `data/` folder in the project root. The `-v` flag mounts it into the container at `/data`.

### 4. Run — Streamlit mode

Launch the web UI for uploading and processing audio files in the browser:

```bash
# Linux / macOS
docker run --rm \
  --env-file .env \
  -p 8501:8501 \
  medical-dictation \
  streamlit run src/medical_dictation/streamlit_app.py --server.address 0.0.0.0

# Windows (cmd / PowerShell)
docker run --rm --env-file .env -p 8501:8501 medical-dictation streamlit run src/medical_dictation/streamlit_app.py --server.address 0.0.0.0
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Local Development (without Docker)

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- `ffmpeg` installed on your system (required by faster-whisper)

### Setup

```bash
# 1. Install all dependencies (including dev/Streamlit)
uv sync

# 2. Configure environment
cp .env.example .env
# Edit .env with your API key and preferred model
```

### CLI Usage

```bash
uv run medical-dictation --audio path/to/recording.wav
```

Optional flags:

| Flag              | Description                          | Default                             |
| ----------------- | ------------------------------------ | ----------------------------------- |
| `--whisper-model` | Whisper model size (tiny … large-v3) | `WHISPER_MODEL_SIZE` env or `small` |

The structured JSON is printed to **stdout**; progress messages go to stderr.

### Streamlit UI

```bash
uv run streamlit run src/medical_dictation/streamlit_app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Configuration

All configuration is done via environment variables (see `.env.example`):

| Variable             | Description                            | Default       |
| -------------------- | -------------------------------------- | ------------- |
| `LLM_MODEL`          | LiteLLM model identifier               | `gpt-4o-mini` |
| `OPENAI_API_KEY`     | OpenAI API key (if using OpenAI)       | —             |
| `ANTHROPIC_API_KEY`  | Anthropic API key (if using Anthropic) | —             |
| `WHISPER_MODEL_SIZE` | faster-whisper model size              | `small`       |

LiteLLM supports [many providers](https://docs.litellm.ai/docs/providers) — set `LLM_MODEL` to any supported identifier and provide the matching API key.

---

## Output Format

```json
{
  "patient_complaint": "...",
  "findings": "...",
  "diagnosis": "...",
  "next_steps": "...",
  "summary": "..."
}
```

---

## Project Structure

```
├── pyproject.toml              # Dependencies and project metadata (uv)
├── .env.example                # Environment variable template
├── Dockerfile                  # Docker build for CLI and Streamlit
├── .dockerignore               # Keeps secrets and caches out of the image
├── README.md
└── src/
    └── medical_dictation/
        ├── __init__.py
        ├── transcriber.py      # Whisper-based German transcription
        ├── extractor.py        # LLM clinical summary extraction via LiteLLM
        ├── cli.py              # CLI entry point
        └── streamlit_app.py    # Streamlit web UI
```
