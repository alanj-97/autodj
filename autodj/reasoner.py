"""LLM reasoning layer: run Gemma 4 E2B via mlx-vlm and return a TransitionPlan."""

from functools import lru_cache
from pathlib import Path

from autodj.schemas import TrackFeatures, TransitionPlan
from autodj.prompt import build as build_user_message

MODEL_ID = "mlx-community/gemma-4-e2b-it-4bit"
_SYSTEM_PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "transition_system.md"
_MAX_TOKENS = 1000
_SEP = "─" * 64


@lru_cache(maxsize=1)
def _load_model():
    """Load and cache the model + processor (runs once per process)."""
    from mlx_vlm import load
    from mlx_vlm.utils import load_config
    model, processor = load(MODEL_ID)
    config = load_config(MODEL_ID)
    return model, processor, config


def generate(track1: TrackFeatures, track2: TrackFeatures) -> TransitionPlan:
    """Run the transition prompt through Gemma 4 E2B and return a validated TransitionPlan."""
    from mlx_vlm import generate as vlm_generate
    from mlx_vlm.prompt_utils import apply_chat_template
    from autodj import schemas

    system_prompt = _SYSTEM_PROMPT_PATH.read_text()
    # mlx_vlm apply_chat_template expects a plain string; prepend the system
    # prompt directly so the model sees the full instruction context.
    combined_message = f"{system_prompt}\n\n---\n\n{build_user_message(track1, track2)}"

    model, processor, config = _load_model()

    prompt = apply_chat_template(
        processor, config, combined_message, num_images=0
    )

    result = vlm_generate(model, processor, prompt, max_tokens=_MAX_TOKENS, verbose=False)
    raw = result.text

    print(f"\n{_SEP} RAW MODEL OUTPUT {_SEP}")
    print(raw)
    print(f"{_SEP} END MODEL OUTPUT {_SEP}\n")

    return schemas.parse(raw)
