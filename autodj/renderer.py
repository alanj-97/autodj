"""Audio rendering: execute the transition plan and write a blended .mp3 file."""

import logging
import warnings
from pathlib import Path

from pydub import AudioSegment

from autodj.schemas import TransitionPlan

log = logging.getLogger(__name__)

OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"

_UNIMPLEMENTED = {"pitch_adjust"}


def _apply_echo_out(segment: AudioSegment) -> AudioSegment:
    """Stutter-dissolve: split into 4 equal chunks at 100%, 75%, 50%, 25% amplitude."""
    chunk_ms = max(1, len(segment) // 4)
    # Amplitude steps expressed as dB gain: 0, -2.5, -6, -12 dB ≈ 100/75/50/25%
    db_steps = [0.0, -2.5, -6.0, -12.0]
    chunks = []
    for i, db in enumerate(db_steps):
        start = i * chunk_ms
        end = start + chunk_ms if i < 3 else len(segment)
        chunks.append(segment[start:end] + db)
    return sum(chunks, AudioSegment.empty())


def _apply_eq_filter(segment: AudioSegment) -> AudioSegment:
    """Approximate low-cut EQ by reducing the segment volume 6 dB."""
    return segment - 6


def render(
    track1_path: Path,
    track2_path: Path,
    plan: TransitionPlan,
    output_path: Path,
) -> Path:
    """Blend two tracks according to the transition plan and write the output .mp3."""
    OUTPUTS_DIR.mkdir(exist_ok=True)

    seg1 = AudioSegment.from_file(str(track1_path))
    seg2 = AudioSegment.from_file(str(track2_path))

    cue_out_ms = int(plan.track1_cue_out * 1000)
    cue_in_ms  = int(plan.track2_cue_in  * 1000)
    blend_ms   = int(plan.blend_duration  * 1000)

    action_types = {step.action_type for step in plan.steps}

    for at in action_types & _UNIMPLEMENTED:
        warnings.warn(f"renderer: '{at}' is not yet implemented — skipping.")

    # Isolate the track1 blend window so modifiers operate on it only
    track1_pre   = seg1[:cue_out_ms]
    track1_blend = seg1[cue_out_ms : cue_out_ms + blend_ms]
    track2_body  = seg2[cue_in_ms:]

    if "eq_filter" in action_types:
        track1_blend = _apply_eq_filter(track1_blend)

    if "echo_out" in action_types:
        track1_blend = _apply_echo_out(track1_blend)

    if "crossfade" in action_types:
        track1_fading = track1_blend.fade_out(blend_ms)
        track2_fading = track2_body[:blend_ms].fade_in(blend_ms)
        track2_tail   = track2_body[blend_ms:]
        result = track1_pre + track1_fading.overlay(track2_fading) + track2_tail

    elif "cut" in action_types or "echo_out" in action_types:
        # echo_out dissolves the blend window, then hard-cuts to track2
        result = track1_pre + track1_blend + track2_body

    else:
        log.warning("renderer: no recognised action_type found; falling back to hard cut.")
        result = track1_pre + track2_body

    out = OUTPUTS_DIR / output_path.name
    result.export(str(out), format="mp3")
    return out
