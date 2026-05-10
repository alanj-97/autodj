"""Tests for autodj.renderer — audio blending and .mp3 output."""

import pytest
from pathlib import Path
from autodj.schemas import TransitionPlan, TransitionStep


def _make_plan(action_type: str = "crossfade") -> TransitionPlan:
    return TransitionPlan(
        track1_cue_out=3.0,
        track2_cue_in=0.0,
        blend_duration=2.0,
        bpm_match_strategy="Same BPM, no stretch needed.",
        steps=[
            TransitionStep(time_offset=0.0, action_type=action_type, action="blend"),
            TransitionStep(time_offset=1.0, action_type=action_type, action="finish"),
        ],
        notes="Test plan.",
    )


def _make_wav(path: Path, duration_s: int = 10, sr: int = 22050) -> Path:
    import numpy as np
    import soundfile as sf
    y = (np.sin(2 * np.pi * 440 * np.linspace(0, duration_s, sr * duration_s)) * 0.5).astype(np.float32)
    sf.write(str(path), y, sr)
    return path


def test_render_creates_output_file(tmp_path):
    """render() should write a .mp3 file at the output path."""
    from autodj.renderer import render

    t1 = _make_wav(tmp_path / "t1.wav")
    t2 = _make_wav(tmp_path / "t2.wav")
    out = render(t1, t2, _make_plan("crossfade"), Path("blend.mp3"))

    assert out.exists()
    assert out.suffix == ".mp3"


def test_render_output_is_nonzero(tmp_path):
    """The rendered .mp3 must be a non-empty file."""
    from autodj.renderer import render

    t1 = _make_wav(tmp_path / "t1.wav")
    t2 = _make_wav(tmp_path / "t2.wav")
    out = render(t1, t2, _make_plan("crossfade"), Path("blend.mp3"))

    assert out.stat().st_size > 0


def test_render_cut_creates_file(tmp_path):
    """render() with a cut plan should also produce a valid .mp3."""
    from autodj.renderer import render

    t1 = _make_wav(tmp_path / "t1.wav")
    t2 = _make_wav(tmp_path / "t2.wav")
    out = render(t1, t2, _make_plan("cut"), Path("cut_blend.mp3"))

    assert out.exists()
    assert out.stat().st_size > 0


def test_render_echo_out_creates_file(tmp_path):
    """render() with echo_out plan should produce a valid .mp3."""
    from autodj.renderer import render

    t1 = _make_wav(tmp_path / "t1.wav")
    t2 = _make_wav(tmp_path / "t2.wav")
    out = render(t1, t2, _make_plan("echo_out"), Path("echo_blend.mp3"))

    assert out.exists()
    assert out.stat().st_size > 0


def test_render_eq_filter_creates_file(tmp_path):
    """render() with eq_filter plan should produce a valid .mp3."""
    from autodj.renderer import render

    t1 = _make_wav(tmp_path / "t1.wav")
    t2 = _make_wav(tmp_path / "t2.wav")
    out = render(t1, t2, _make_plan("eq_filter"), Path("eq_blend.mp3"))

    assert out.exists()
    assert out.stat().st_size > 0


def test_render_still_unimplemented_warns(tmp_path):
    """pitch_adjust is still unimplemented and should emit a warning."""
    import warnings
    from autodj.renderer import render

    t1 = _make_wav(tmp_path / "t1.wav")
    t2 = _make_wav(tmp_path / "t2.wav")

    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        render(t1, t2, _make_plan("pitch_adjust"), Path("pitch_blend.mp3"))

    assert any("pitch_adjust" in str(warning.message) for warning in w)
