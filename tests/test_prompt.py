"""Tests for autodj.prompt — JSON serialisation for the LLM user turn."""

import json
import pytest
from autodj.schemas import TrackFeatures
from autodj.prompt import build

TRACK1 = TrackFeatures(
    filename="a.mp3", duration_seconds=210.0, bpm=126.0, key="C major", camelot="8B",
    energy_profile=[0.1, 0.8, 1.0, 0.9, 0.4], beat_positions=[0.48, 0.95, 1.43],
    intro_end=32.0, outro_start=180.0,
)
TRACK2 = TrackFeatures(
    filename="b.mp3", duration_seconds=240.0, bpm=128.0, key="G major", camelot="9B",
    energy_profile=[0.2, 0.7, 1.0, 0.95, 0.5], beat_positions=[0.47, 0.94, 1.41],
    intro_end=28.0, outro_start=200.0,
)


def test_build_includes_bpm():
    """Rendered prompt must contain the BPM values for both tracks."""
    prompt = build(TRACK1, TRACK2)
    assert "126.0" in prompt
    assert "128.0" in prompt


def test_build_includes_key():
    """Rendered prompt must contain the key for both tracks."""
    prompt = build(TRACK1, TRACK2)
    assert "C major" in prompt
    assert "G major" in prompt


def test_build_omits_beat_positions():
    """beat_positions must not appear in the prompt sent to the LLM."""
    prompt = build(TRACK1, TRACK2)
    assert "beat_positions" not in prompt


def test_build_is_valid_json():
    """The prompt must be parseable JSON with track1 and track2 keys."""
    prompt = build(TRACK1, TRACK2)
    data = json.loads(prompt)
    assert "track1" in data and "track2" in data


def test_build_includes_camelot():
    """Camelot codes must be present so the LLM can apply harmonic rules."""
    prompt = build(TRACK1, TRACK2)
    assert "8B" in prompt
    assert "9B" in prompt
