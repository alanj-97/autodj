"""Pydantic schemas for the LLM transition plan output. Validates before rendering."""

import json
import re
from typing import Literal

from pydantic import BaseModel, Field


class TrackFeatures(BaseModel):
    """Audio features extracted from a single track."""

    filename: str
    duration_seconds: float
    bpm: float
    key: str
    camelot: str
    energy_profile: list[float]
    beat_positions: list[float]
    intro_end: float = Field(..., description="Seconds where the intro ends and main body begins.")
    outro_start: float = Field(..., description="Seconds where the outro begins.")


class TransitionStep(BaseModel):
    """A single action in the transition sequence."""

    time_offset: float = Field(..., description="Seconds from the start of the blend window.")
    action_type: Literal["crossfade", "cut", "eq_filter", "echo_out", "pitch_adjust"]
    action: str = Field(..., description="Description of the DJ action to perform.")


class TransitionPlan(BaseModel):
    """Full structured output produced by the LLM reasoning layer."""

    track1_cue_out: float = Field(..., description="Point in track 1 (seconds) where the blend begins.")
    track2_cue_in: float = Field(..., description="Point in track 2 (seconds) where it enters the mix.")
    blend_duration: float = Field(..., description="Overlap duration in seconds.")
    bpm_match_strategy: str = Field(..., description="How to reconcile BPM difference.")
    steps: list[TransitionStep]
    notes: str = Field(..., description="Human-readable summary of the transition plan.")


def parse(raw_json: str) -> TransitionPlan:
    """Parse and validate the LLM's raw JSON output into a TransitionPlan.

    Strips markdown code fences if present before parsing.
    Raises ValueError with a descriptive message on invalid JSON or schema mismatch.
    """
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_json.strip())
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"LLM output is not valid JSON: {exc}") from exc

    try:
        return TransitionPlan.model_validate(data)
    except Exception as exc:
        raise ValueError(f"Transition plan failed schema validation: {exc}") from exc
