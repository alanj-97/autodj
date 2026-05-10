# AutoDJ

Local offline DJ transition assistant. Two songs in, blended audio out.
Runs entirely on-device using Apple Silicon via MLX. No cloud, no API calls.

## Status

**v1 complete and working end-to-end.** Full pipeline runs: feature extraction → LLM reasoning → JSON validation → audio render → .mp3 output. 25 tests passing.

## Hardware
MacBook M3 Pro — use mlx_vlm for all inference, not mlx_lm, transformers, or ollama.

## Current model
`mlx-community/gemma-4-e2b-it-4bit` via `mlx_vlm`

Note: Gemma 4 E2B/E4B are vision-language models that require mlx_vlm, not mlx_lm.

## Project goal
ML engineering portfolio project demonstrating:
- Audio feature extraction pipeline (librosa)
- Quantized VLM as creative reasoning layer (Gemma 4 E2B via mlx_vlm)
- Structural segmentation for cue point detection (librosa.segment.agglomerative)
- Structured JSON output enforced via prompt + pydantic validation
- On-device inference pipeline targeting iPhone/edge deployment

## Stack
- Python 3.11+
- librosa — audio feature extraction and structural segmentation
- yt-dlp — YouTube audio download
- mlx_vlm — local VLM inference (Apple Silicon native)
- pydub + ffmpeg — audio rendering and blending
- typer — CLI interface
- pydantic — output schema validation

## Architecture
```
audio input (local file or YouTube URL)
  → ingest.py       (download if URL, load audio)
  → features.py     (BPM, key/Camelot, energy profile, structural segmentation, cue points)
  → prompt.py       (serialize TrackFeatures to JSON, omit beat_positions)
  → reasoner.py     (Gemma 4 E2B via mlx_vlm — system prompt from prompts/transition_system.md)
  → schemas.py      (validate TransitionPlan JSON with pydantic)
  → renderer.py     (execute blend with pydub)
  → outputs/        (blended .mp3)
```

## Renderer — implemented action types
- `crossfade` — fade_out on track 1 tail, fade_in on track 2 head, overlay
- `cut` — hard splice at track1_cue_out, no overlap
- `echo_out` — stutter-dissolve: 4 chunks at 100/75/50/25% amplitude
- `eq_filter` — 6 dB volume reduction on track 1 blend window (approximates bass rolloff)
- `pitch_adjust` — **not yet implemented**, emits warning and falls back to cut

## Known issues
- Gemma occasionally hallucinates key compatibility reasoning in the `notes` field even when the Camelot rules in the system prompt should prevent it. The hard rules section may need reinforcing or the few-shot examples extended.

## Next phase — beat-synced mixing
- **Iteration 1**: timestretch via `librosa.effects.time_stretch()`
- **Iteration 2**: phase/downbeat alignment using `beat_positions`
- **Iteration 3**: proper EQ crossfade with `pedalboard`
- **Iteration 4**: longer blend windows (32 bars)
- **Iteration 5**: phrase-locked cue points

## Principles
- Model is the reasoning layer only — not doing signal processing
- Feature extraction and LLM reasoning are cleanly separated modules
- Structured JSON output always validated before rendering
- Fail loudly with clear errors at each pipeline stage
- Prompt text lives in `prompts/` — never inside Python files

## Key commands
- `make setup` — create venv and install all dependencies
- `make test` — run pytest (25 tests)
- `make run ARGS="mix <track1> <track2>"` — full pipeline
- `python main.py mix <track1> <track2>` — full pipeline
- `python main.py analyze <track>` — inspect features for a single track
- `python main.py download <youtube_url>` — download audio only

## What to avoid
- Do not use ollama
- Do not use mlx_lm — the current model requires mlx_vlm
- Do not use transformers or bitsandbytes
- Do not make any external API calls during inference
- Do not put prompt text inside Python files — it lives in prompts/

## Environment
- Always use the local venv at `.venv/`
- Never install packages globally
- Activate with: `source .venv/bin/activate`
