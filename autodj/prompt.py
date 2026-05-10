"""Build the LLM prompt from extracted track features using the template in prompts/."""

import json
from pathlib import Path
from autodj.schemas import TrackFeatures

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def _strip_beat_positions(features: TrackFeatures) -> dict:
    data = features.model_dump()
    data.pop("beat_positions", None)
    return data


def build(track1: TrackFeatures, track2: TrackFeatures) -> str:
    """Serialize both tracks as JSON (without beat_positions) for the LLM user turn."""
    payload = {
        "track1": _strip_beat_positions(track1),
        "track2": _strip_beat_positions(track2),
    }
    return json.dumps(payload, indent=2)
