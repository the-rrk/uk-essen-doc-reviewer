"""Clinical summary extraction from a German transcript using LiteLLM."""

from __future__ import annotations

import json
import os

import litellm

SYSTEM_PROMPT = """\
You are a medical documentation assistant specializing in German clinical language.

You will receive a transcript of a German medical dictation. Your task is to
extract as much structured clinical information as possible and return it as a
JSON object with exactly these keys:

- "patient_complaint": Why the patient presented or the main medical topic discussed (in German).
- "findings": Key clinical findings, observations, or medical facts mentioned (in German).
- "diagnosis": The stated or suspected diagnosis, condition, or disease discussed (in German).
- "next_steps": Recommended next steps, treatments, preventive measures, or follow-ups (in German).
- "summary": A brief overall summary of the medical content in 1-2 sentences (in German).

Rules:
1. Output ONLY valid JSON – no markdown fences, no extra text.
2. Try hard to populate every field based on the medical content. Infer reasonable
   values from context when information is implied but not explicitly stated.
3. Only set a field to null if there is truly no relevant information at all.
4. Even if the transcript is a general medical statement rather than a patient
   encounter, map the medical content to the appropriate fields.
5. Keep each value brief but accurate.
"""


def extract_clinical_summary(transcript: str) -> dict:
    """Send the transcript to an LLM and return the structured clinical summary.

    The model is determined by the LLM_MODEL environment variable (default:
    ``gpt-4o-mini``).  API keys are read from environment variables as well
    (e.g. OPENAI_API_KEY, ANTHROPIC_API_KEY).

    Args:
        transcript: German medical dictation transcript.

    Returns:
        A dict with keys ``patient_complaint``, ``findings``, ``diagnosis``,
        ``next_steps``, and ``summary``.
    """
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")

    response = litellm.completion(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": transcript},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content  # type: ignore[union-attr]

    try:
        return json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"LLM did not return valid JSON. Raw response:\n{content}"
        ) from exc
