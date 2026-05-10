"""Audio ingestion: download from YouTube or load a local file as a numpy array."""

from pathlib import Path
import numpy as np


def download(url: str, output_dir: Path) -> Path:
    """Download audio from a YouTube URL with yt-dlp and return the local file path."""
    pass


def load(path: Path) -> tuple[np.ndarray, int]:
    """Load an audio file with librosa and return (waveform, sample_rate)."""
    pass
