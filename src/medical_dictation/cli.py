"""CLI entry-point for the German medical dictation pipeline."""

from __future__ import annotations

import argparse
import json
import sys

from dotenv import load_dotenv


def main(argv: list[str] | None = None) -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Transcribe a German medical dictation and extract a structured clinical summary.",
    )
    parser.add_argument(
        "--audio",
        required=True,
        help="Path to a WAV or MP3 audio file.",
    )
    parser.add_argument(
        "--whisper-model",
        default=None,
        help="Whisper model size (tiny, base, small, medium, large-v3). "
        "Defaults to WHISPER_MODEL_SIZE env var or 'small'.",
    )
    args = parser.parse_args(argv)

    # Lazy imports so that heavy libraries are only loaded when actually needed.
    from medical_dictation.extractor import extract_clinical_summary
    from medical_dictation.transcriber import transcribe

    print(f"Transcribing {args.audio} …", file=sys.stderr)
    transcript = transcribe(args.audio, model_size=args.whisper_model)
    print(f"Transcript: {transcript}\n", file=sys.stderr)

    print("Extracting clinical summary …", file=sys.stderr)
    summary = extract_clinical_summary(transcript)

    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
