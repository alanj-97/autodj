"""CLI entry point for AutoDJ. Commands: mix, analyze, download."""

import typer
from pathlib import Path

app = typer.Typer(help="AutoDJ — on-device DJ transition assistant.")


@app.command()
def mix(track1: str, track2: str, output: str = "blend.mp3"):
    """Run the full pipeline: analyze two tracks and render a blended transition."""
    import traceback
    from autodj import features, reasoner, renderer

    try:
        print("Extracting features from track 1...")
        f1 = features.extract(Path(track1))
        print(f"  {f1.bpm:.1f} BPM  |  {f1.key}  |  {f1.camelot}  |  {f1.duration_seconds:.1f}s")

        print("Extracting features from track 2...")
        f2 = features.extract(Path(track2))
        print(f"  {f2.bpm:.1f} BPM  |  {f2.key}  |  {f2.camelot}  |  {f2.duration_seconds:.1f}s")

        print("Generating transition plan...")
        plan = reasoner.generate(f1, f2)

        import json
        print(json.dumps(plan.model_dump(), indent=2))

        print("Rendering blend...")
        out_path = renderer.render(Path(track1), Path(track2), plan, Path(output))
        print(f"Done — written to {out_path}")

    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()


@app.command()
def analyze(track: str):
    """Extract and print audio features for a single track."""
    pass


@app.command()
def download(youtube_url: str, output_dir: str = "."):
    """Download audio from a YouTube URL via yt-dlp."""
    pass


if __name__ == "__main__":
    app()
