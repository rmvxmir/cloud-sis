"""
triage_engine.py — Core LLM pipeline orchestration using the Gemini API (google-genai SDK).
"""

from __future__ import annotations
import json
import re
import sys
from google import genai
from google.genai import types
from pydantic import ValidationError

from config import MODEL_NAME, TEMPERATURE, MAX_TOKENS, SYSTEM_PROMPT
from schemas import TriageResult, fallback_result
from utils import log_cost


def _extract_json(text: str) -> str:
    """
    Strip markdown code fences and return the raw JSON string.
    Handles: ```json ... ```, ``` ... ```, and plain JSON.
    """
    # Match ```json ... ``` or ``` ... ```
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text.strip()


class TriageEngine:
    def __init__(self, api_key: str):
        # google-genai: one client instance, key passed at construction
        self._client = genai.Client(api_key=api_key)

    def run(self, raw_ticket: str) -> tuple[TriageResult, dict]:
        """
        Process a raw ticket string through the Gemini triage pipeline.

        Returns:
            result  — TriageResult (validated Pydantic model)
            cost    — dict with token usage and estimated cost
        """
        if not raw_ticket or not raw_ticket.strip():
            raise ValueError("Ticket text is empty.")

        # ── API call ──────────────────────────────────────────────────────────
        try:
            response = self._client.models.generate_content(
                model=MODEL_NAME,
                contents=f"Ticket:\n{raw_ticket.strip()}",
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=TEMPERATURE,
                    max_output_tokens=MAX_TOKENS,
                    response_mime_type="application/json",  # instructs model to return JSON
                ),
            )
        except Exception as api_err:
            raise RuntimeError(f"Gemini API error: {api_err}") from api_err

        # ── Token cost logging ────────────────────────────────────────────────
        usage = response.usage_metadata
        cost = log_cost(
            prompt_tokens=usage.prompt_token_count or 0,
            completion_tokens=usage.candidates_token_count or 0,
        )

        # ── Parse & validate output ───────────────────────────────────────────
        raw_content = response.text or ""
        cleaned = _extract_json(raw_content)

        try:
            data = json.loads(cleaned)
            result = TriageResult(**data)
        except (json.JSONDecodeError, ValidationError, TypeError) as parse_err:
            # Log to stderr so it's visible in the Streamlit terminal
            print(
                f"[triage] Parse error ({type(parse_err).__name__}): {parse_err}\n"
                f"[triage] Raw response was: {raw_content[:400]}",
                file=sys.stderr,
            )
            result = fallback_result(str(parse_err))

        return result, cost
