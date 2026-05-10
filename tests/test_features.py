"""Tests for autodj.features — BPM, key, energy, and cue point extraction."""

import pytest
from pathlib import Path

SAMPLE = Path(__file__).parent.parent / "samples" / "test.mp3"


# ---------------------------------------------------------------------------
# Manual validation test — drop samples/test.mp3 to activate
# ---------------------------------------------------------------------------

@pytest.mark.skipif(not SAMPLE.exists(), reason="samples/test.mp3 not present")
def test_extract_sample_and_print():
    """Run the full extraction pipeline and print TrackFeatures for manual inspection."""
    from autodj.features import extract

    features = extract(SAMPLE)
    print("\n--- TrackFeatures ---")
    print(features.model_dump_json(indent=2))
    print("---------------------\n")

    # Sanity assertions so pytest marks it green / red clearly
    assert features.bpm > 0
    assert features.duration_seconds > 0
    assert features.key != ""
    assert features.camelot != ""
    assert 0.0 <= features.intro_end < features.duration_seconds
    assert features.intro_end < features.outro_start <= features.duration_seconds
    assert all(0.0 <= e <= 1.0 for e in features.energy_profile)


# ---------------------------------------------------------------------------
# Unit tests (no audio file required)
# ---------------------------------------------------------------------------

def test_detect_key_major():
    """A chroma vector peaked at C with major-profile shape should return C major."""
    import numpy as np
    from autodj.features import _detect_key, _MAJOR_PROFILE

    idx, mode = _detect_key(_MAJOR_PROFILE)
    assert idx == 0
    assert mode == "major"


def test_detect_key_minor():
    """A chroma vector matching the minor profile rooted at A should return A minor."""
    import numpy as np
    from autodj.features import _detect_key, _MINOR_PROFILE

    # A minor = pitch class index 9
    a_minor_chroma = np.roll(_MINOR_PROFILE, 9)
    idx, mode = _detect_key(a_minor_chroma)
    assert idx == 9
    assert mode == "minor"


def test_energy_profile_normalized():
    """Energy profile values must all be in [0, 1]."""
    import numpy as np
    from autodj.features import extract
    pytest.importorskip("librosa")

    # Generate a short synthetic sine wave and write it to a temp file
    import soundfile as sf
    import tempfile, os

    sr = 22050
    t = np.linspace(0, 10, sr * 10)
    y = (np.sin(2 * np.pi * 440 * t) * 0.5).astype(np.float32)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        sf.write(f.name, y, sr)
        tmp_path = Path(f.name)

    try:
        features = extract(tmp_path)
        assert all(0.0 <= e <= 1.0 for e in features.energy_profile)
    finally:
        os.unlink(tmp_path)


def test_cue_points_within_duration():
    """intro_end must precede outro_start, both within track duration."""
    import numpy as np
    import soundfile as sf
    import tempfile, os
    from autodj.features import extract
    pytest.importorskip("librosa")

    # Three distinct spectral sections so agglomerative finds real boundaries:
    # silence → broadband noise → silence.  MFCC features differ sharply at
    # each transition, giving the segmenter clear cut points to work with.
    sr = 22050
    silence_pre  = np.zeros(sr * 10, dtype=np.float32)
    body         = (np.random.randn(sr * 30) * 0.8).astype(np.float32)
    silence_post = np.zeros(sr * 10, dtype=np.float32)
    y = np.concatenate([silence_pre, body, silence_post])

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        sf.write(f.name, y, sr)
        tmp_path = Path(f.name)

    try:
        features = extract(tmp_path)
        assert 0.0 <= features.intro_end < features.duration_seconds
        assert features.intro_end < features.outro_start <= features.duration_seconds
    finally:
        os.unlink(tmp_path)


def test_cue_points_fallback_on_degenerate_audio():
    """Fallback to 10% / 88% when segmentation yields no usable boundaries."""
    import numpy as np
    import soundfile as sf
    import tempfile, os
    from autodj.features import extract
    pytest.importorskip("librosa")

    # A constant-amplitude tone has identical MFCC frames throughout.
    # Agglomerative will still return k boundaries, but they may all cluster
    # at the start — exercising the fallback guard in features.py.
    sr = 22050
    t = np.linspace(0, 30, sr * 30)
    y = (np.sin(2 * np.pi * 440 * t) * 0.5).astype(np.float32)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        sf.write(f.name, y, sr)
        tmp_path = Path(f.name)

    try:
        features = extract(tmp_path)
        assert 0.0 <= features.intro_end < features.duration_seconds
        assert features.intro_end < features.outro_start <= features.duration_seconds
    finally:
        os.unlink(tmp_path)
