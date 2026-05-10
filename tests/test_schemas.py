"""Tests for autodj.schemas — JSON validation and TransitionPlan parsing."""

import pytest


VALID_JSON = """
{
    "blend_start": 180.0,
    "blend_end": 10.0,
    "blend_duration": 16.0,
    "bpm_match_strategy": "time-stretch track 2 by 2%",
    "steps": [
        {"time_offset": 0.0, "action": "fade in track 2"},
        {"time_offset": 8.0, "action": "fade out track 1"}
    ],
    "notes": "Smooth energy-matched transition."
}
"""


def test_parse_valid_json():
    """parse() should return a TransitionPlan for well-formed JSON."""
    pass


def test_parse_raises_on_missing_field():
    """parse() should raise a validation error when a required field is absent."""
    pass


def test_parse_raises_on_invalid_json():
    """parse() should raise on malformed JSON."""
    pass
