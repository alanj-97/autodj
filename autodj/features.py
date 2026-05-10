"""Audio feature extraction: BPM, key, energy, beat positions, and cue points."""

import numpy as np
import librosa
from pathlib import Path

from autodj.schemas import TrackFeatures

# Krumhansl-Schmuckler tonal hierarchy profiles
_MAJOR_PROFILE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
_MINOR_PROFILE = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

# Index 0=C, 1=Db, 2=D, 3=Eb, 4=E, 5=F, 6=F#, 7=G, 8=Ab, 9=A, 10=Bb, 11=B
_KEY_NAMES    = ["C",  "Db", "D",  "Eb", "E",  "F",  "F#", "G",  "Ab", "A",  "Bb", "B"]
_CAMELOT_MAJOR = ["8B", "3B", "10B","5B", "12B","7B", "2B", "9B", "4B", "11B","6B", "1B"]
_CAMELOT_MINOR = ["5A", "12A","7A", "2A", "9A", "4A", "11A","6A", "1A", "8A", "3A", "10A"]

_HOP_LENGTH = 512


def _detect_key(chroma_mean: np.ndarray) -> tuple[int, str]:
    """Return (pitch_class_index, mode) using Krumhansl-Schmuckler correlation."""
    major_scores = [
        np.corrcoef(np.roll(_MAJOR_PROFILE, i), chroma_mean)[0, 1] for i in range(12)
    ]
    minor_scores = [
        np.corrcoef(np.roll(_MINOR_PROFILE, i), chroma_mean)[0, 1] for i in range(12)
    ]
    best_maj = int(np.argmax(major_scores))
    best_min = int(np.argmax(minor_scores))
    if major_scores[best_maj] >= minor_scores[best_min]:
        return best_maj, "major"
    return best_min, "minor"


def extract(path: Path) -> TrackFeatures:
    """Load an audio file and return a fully populated TrackFeatures instance."""
    y, sr = librosa.load(str(path), mono=True)
    y, _ = librosa.effects.trim(y, top_db=40)
    duration = float(librosa.get_duration(y=y, sr=sr))

    # BPM and beat grid
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    bpm = float(np.atleast_1d(tempo)[0])
    beat_times = librosa.frames_to_time(beat_frames, sr=sr).tolist()

    # Key and Camelot via chroma CQT
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    key_idx, mode = _detect_key(chroma.mean(axis=1))
    key_str = f"{_KEY_NAMES[key_idx]} {mode}"
    camelot = _CAMELOT_MAJOR[key_idx] if mode == "major" else _CAMELOT_MINOR[key_idx]

    # Frame-level RMS — used for energy profile and threshold crossings
    rms = librosa.feature.rms(y=y, hop_length=_HOP_LENGTH)[0]
    rms_times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=_HOP_LENGTH)

    # Energy profile: interpolate RMS to one value every 5 s, then normalize 0–1
    sample_times = np.arange(0.0, duration, 5.0)
    energy_samples = np.interp(sample_times, rms_times, rms)
    max_e = energy_samples.max()
    energy_profile = (energy_samples / max_e).tolist() if max_e > 0 else [0.0] * len(energy_samples)

    # Structural segmentation via MFCC + agglomerative clustering (k=6 segments)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    bound_frames = librosa.segment.agglomerative(mfcc, k=6)
    bound_times = librosa.frames_to_time(bound_frames, sr=sr, hop_length=_HOP_LENGTH).tolist()
    print(f"[features] segment boundaries (s): {[round(t, 2) for t in bound_times]}")

    beat_arr = np.array(beat_times) if beat_times else np.array([])

    # intro_end: first boundary strictly after the 5-s opening
    intro_candidates = [t for t in bound_times if t > 5.0]
    # outro_start: last boundary strictly before the 5-s closing window
    outro_candidates = [t for t in bound_times if t < duration - 5.0]

    if intro_candidates and outro_candidates and intro_candidates[0] < outro_candidates[-1]:
        intro_raw = intro_candidates[0]
        outro_raw = outro_candidates[-1]
    else:
        intro_raw = 0.10 * duration
        outro_raw = 0.88 * duration

    def _snap(t: float) -> float:
        if len(beat_arr) == 0:
            return t
        return float(beat_arr[np.argmin(np.abs(beat_arr - t))])

    intro_end = _snap(intro_raw)
    outro_start = _snap(outro_raw)

    # Guard: if snap collapsed both to the same beat, fall back through raw → percentages
    if intro_end >= outro_start:
        intro_end = intro_raw
        outro_start = outro_raw
    if intro_end >= outro_start:
        intro_end = 0.10 * duration
        outro_start = 0.88 * duration

    return TrackFeatures(
        filename=path.name,
        duration_seconds=round(duration, 3),
        bpm=round(bpm, 2),
        key=key_str,
        camelot=camelot,
        energy_profile=[round(e, 4) for e in energy_profile],
        beat_positions=[round(t, 4) for t in beat_times],
        intro_end=round(intro_end, 3),
        outro_start=round(outro_start, 3),
    )
