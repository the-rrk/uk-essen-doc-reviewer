# ── Build stage ────────────────────────────────────────────────────
FROM python:3.12-slim AS base

# System deps: ffmpeg is required by faster-whisper for audio decoding.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install uv (fast Python package manager).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copy dependency metadata first for better layer caching.
COPY pyproject.toml ./

# Install all dependencies (including streamlit dev dep).
RUN uv sync --no-install-project

# Copy application source.
COPY src/ src/

# Install the project itself.
RUN uv sync

# Expose Streamlit port.
EXPOSE 8501

# Default: run the CLI.  Override CMD to launch Streamlit instead.
# Examples:
#   CLI:       docker run --env-file .env medical-dictation --audio /data/recording.wav
#   Streamlit: docker run --env-file .env -p 8501:8501 medical-dictation streamlit
ENTRYPOINT ["uv", "run"]
CMD ["medical-dictation", "--help"]
