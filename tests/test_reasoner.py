"""Tests for autodj.reasoner — mlx-vlm generation (mocked to avoid model load)."""

import json
import pytest
from unittest.mock import patch, MagicMock
from autodj.schemas import TrackFeatures, TransitionPlan

TRACK1 = TrackFeatures(
    filename="a.mp3", duration_seconds=210.0, bpm=126.0, key="C major", camelot="8B",
    energy_profile=[0.1, 0.8, 1.0, 0.9, 0.4], beat_positions=[0.48, 0.95],
    intro_end=32.0, outro_start=180.0,
)
TRACK2 = TrackFeatures(
    filename="b.mp3", duration_seconds=240.0, bpm=128.0, key="G major", camelot="9B",
    energy_profile=[0.2, 0.7, 1.0, 0.95, 0.5], beat_positions=[0.47, 0.94],
    intro_end=28.0, outro_start=200.0,
)

_VALID_PLAN_JSON = json.dumps({
    "track1_cue_out": 180.0,
    "track2_cue_in": 12.0,
    "blend_duration": 16.0,
    "bpm_match_strategy": "Timestretch track 1 from 126 to 128 BPM (+1.6%).",
    "steps": [
        {"time_offset": 0.0, "action_type": "eq_filter", "action": "High-pass track 2 below 200 Hz."},
        {"time_offset": 8.0, "action_type": "crossfade", "action": "Linear crossfade over 8 seconds."},
    ],
    "notes": "Clean one-step Camelot move, minimal BPM stretch.",
})


def _fake_result(text: str) -> MagicMock:
    """MagicMock shaped like mlx_vlm.GenerationResult."""
    r = MagicMock()
    r.text = text
    return r


def _mock_load():
    """Return (model, processor, config) matching _load_model()'s return shape."""
    return MagicMock(), MagicMock(), {}


def test_generate_returns_transition_plan():
    """generate() should parse the model output and return a TransitionPlan."""
    from autodj.reasoner import generate

    with patch("autodj.reasoner._load_model", return_value=_mock_load()), \
         patch("mlx_vlm.prompt_utils.apply_chat_template", return_value="<prompt>"), \
         patch("mlx_vlm.generate", return_value=_fake_result(_VALID_PLAN_JSON)):
        result = generate(TRACK1, TRACK2)

    assert isinstance(result, TransitionPlan)


def test_generate_passes_model_output_to_parse():
    """generate() must forward raw model text to schemas.parse() unchanged."""
    from autodj.reasoner import generate
    from autodj import schemas

    with patch("autodj.reasoner._load_model", return_value=_mock_load()), \
         patch("mlx_vlm.prompt_utils.apply_chat_template", return_value="<prompt>"), \
         patch("mlx_vlm.generate", return_value=_fake_result(_VALID_PLAN_JSON)), \
         patch("autodj.schemas.parse", wraps=schemas.parse) as mock_parse:
        generate(TRACK1, TRACK2)

    mock_parse.assert_called_once_with(_VALID_PLAN_JSON)


def test_generate_raises_on_invalid_model_output():
    """generate() should propagate ValueError when the model returns bad JSON."""
    from autodj.reasoner import generate

    with patch("autodj.reasoner._load_model", return_value=_mock_load()), \
         patch("mlx_vlm.prompt_utils.apply_chat_template", return_value="<prompt>"), \
         patch("mlx_vlm.generate", return_value=_fake_result("not json at all")):
        with pytest.raises(ValueError, match="not valid JSON"):
            generate(TRACK1, TRACK2)
