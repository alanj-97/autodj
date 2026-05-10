# AutoDJ

Local offline DJ transition assistant. Two songs in, blended audio out.
Runs entirely on-device using Apple Silicon via MLX. No cloud, no API calls.

## Hardware
MacBook M3 Pro — use mlx-lm for all inference, not transformers or ollama.

## Project goal
ML engineering portfolio project demonstrating:
- Audio feature extraction pipeline (librosa)
- Quantized LLM as creative reasoning layer (Gemma 4 2B via mlx-lm)
- Structured JSON output enforced via prompt + pydantic validation
- On-device inference pipeline targeting iPhone/edge deployment

## Stack
- Python 3.11+
- librosa — audio feature extraction
- yt-dlp — YouTube audio download  
- mlx-lm — local LLM inference (Apple Silicon native)
- pydub + ffmpeg — audio rendering and blending
- typer — CLI interface
- pydantic — output schema validation

## Architecture
audio input (local file or YouTube URL)
  → ingest.py (download if URL, load audio)
  → features.py (BPM, key, energy, beats, cue points)
  → prompt.py (build structured prompt from features)
  → reasoner.py (Gemma 4 2B via mlx-lm)
  → schemas.py (validate transition plan JSON)
  → renderer.py (execute blend with pydub)
  → output: blended .mp3 + printed transition notes

## Principles
- Model is the reasoning layer only — not doing signal processing
- Feature extraction and LLM reasoning are cleanly separated modules
- Structured JSON output always validated before rendering
- Fail loudly with clear errors at each pipeline stage

## Key commands
- `python main.py mix <track1> <track2>` — full pipeline
- `python main.py analyze <track>` — inspect features for a single track
- `python main.py download <youtube_url>` — download audio only
- `pytest tests/` — run tests

## What to avoid
- Do not use ollama
- Do not use transformers or bitsandbytes
- Do not make any external API calls during inference
- Do not put prompt text inside Python files — it lives in prompts/

## Environment
- Always use the local venv at `.venv/`
- Never install packages globally
- Activate with: source .venv/bin/activate