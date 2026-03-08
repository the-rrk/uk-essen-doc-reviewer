"""Streamlit web UI for the German medical dictation pipeline."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from medical_dictation.extractor import extract_clinical_summary  # noqa: E402
from medical_dictation.transcriber import transcribe  # noqa: E402

st.set_page_config(page_title="Medical Dictation", page_icon="🩺", layout="wide")
st.title("🩺 German Medical Dictation")
st.markdown("Upload a WAV or MP3 recording of a German medical dictation to get a structured clinical summary.")

uploaded_file = st.file_uploader(
    "Audio file",
    type=["wav", "mp3"],
    help="Supported formats: WAV, MP3",
)

if uploaded_file is not None:
    st.audio(uploaded_file)

    if st.button("Process dictation", type="primary"):
        # Write uploaded bytes to a temp file so faster-whisper can read it.
        suffix = Path(uploaded_file.name).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name

        col_left, col_right = st.columns(2)

        with col_left:
            st.subheader("Transcript")
            with st.spinner("Transcribing audio …"):
                transcript = transcribe(tmp_path)
            st.text_area("Full transcript", transcript, height=300)

        with col_right:
            st.subheader("Clinical Summary")
            with st.spinner("Extracting clinical summary …"):
                summary = extract_clinical_summary(transcript)
            st.json(json.dumps(summary, indent=2, ensure_ascii=False))

        # Clean up temp file
        Path(tmp_path).unlink(missing_ok=True)
