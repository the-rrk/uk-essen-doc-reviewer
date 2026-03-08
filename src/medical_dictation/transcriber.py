"""Audio transcription using faster-whisper for German medical dictation."""

from __future__ import annotations

import os
from functools import lru_cache

from faster_whisper import WhisperModel


@lru_cache(maxsize=1)
def _load_model(model_size: str) -> WhisperModel:
    """Load and cache the Whisper model so it is only initialized once."""
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def transcribe(audio_path: str, model_size: str | None = None) -> str:
    """Transcribe a German audio file and return the full transcript text.

    Args:
        audio_path: Path to a WAV or MP3 file.
        model_size: Whisper model size (tiny, base, small, medium, large-v3).
                    Falls back to the WHISPER_MODEL_SIZE env var, then "small".

    Returns:
        The transcribed text as a single string.
    """
    if model_size is None:
        model_size = os.getenv("WHISPER_MODEL_SIZE", "small")

    model = _load_model(model_size)
    segments, _info = model.transcribe(audio_path, language="de", beam_size=5)
    return " ".join(segment.text.strip() for segment in segments)
