"""
schemas.py — Pydantic models for structured LLM output validation.
"""

from __future__ import annotations
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class ExtractedFields(BaseModel):
    requester: Optional[str] = None
    target_system: Optional[str] = None
    access_level: Optional[str] = None
    employee_name: Optional[str] = None
    start_date: Optional[str] = None
    change_description: Optional[str] = None
    urgency: Optional[Literal["low", "medium", "high"]] = None


class Completeness(BaseModel):
    is_complete: bool
    missing_fields: List[str] = Field(default_factory=list)


class Ambiguity(BaseModel):
    is_ambiguous: bool
    ambiguous_points: List[str] = Field(default_factory=list)


class TriageResult(BaseModel):
    request_type: Literal[
        "access_request",
        "config_change_request",
        "new_employee_onboarding",
        "unknown",
    ]
    extracted_fields: ExtractedFields
    completeness: Completeness
    ambiguity: Ambiguity
    routing_decision: Literal["AUTOMATE", "HUMAN_REVIEW", "NEEDS_CLARIFICATION"]
    routing_rationale: str
    generated_reply: str


# ── Fallback result returned when the LLM output cannot be parsed ────────────
def fallback_result(raw_error: str) -> TriageResult:
    return TriageResult(
        request_type="unknown",
        extracted_fields=ExtractedFields(),
        completeness=Completeness(is_complete=False, missing_fields=[]),
        ambiguity=Ambiguity(is_ambiguous=True, ambiguous_points=["Could not parse AI response."]),
        routing_decision="HUMAN_REVIEW",
        routing_rationale="Triage failed due to a parsing error. Manual review required.",
        generated_reply=(
            "We received your ticket but encountered a processing issue. "
            "A team member will review it shortly."
        ),
    )
