from __future__ import annotations

import argparse
from pathlib import Path

from app.config import Settings
from app.pipeline import SubtitlePipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Japanese video -> Chinese subtitle suite"
    )
    parser.add_argument("--input", required=True, help="Single video file or folder")
    parser.add_argument("--asr-backend", default=None, help="whisperx | elevenlabs | finetuned_whisper")
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--device", default=None)
    parser.add_argument("--model", default=None)
    parser.add_argument("--vad-method", default=None, help="silero | pyannote (whisperx only)")
    parser.add_argument("--burn", action="store_true")
    parser.add_argument("--no-burn", action="store_true")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    settings = Settings()

    if args.asr_backend:
        settings.asr_backend = args.asr_backend
    if args.output_dir:
        settings.output_dir = Path(args.output_dir)
    if args.device:
        settings.device = args.device
    if args.model:
        settings.whisper_model = args.model
    if args.vad_method:
        settings.vad_method = args.vad_method
    if args.burn:
        settings.burn_subtitles = True
    if args.no_burn:
        settings.burn_subtitles = False

    pipeline = SubtitlePipeline(settings)
    try:
        pipeline.run_many(Path(args.input))
    except Exception as exc:
        raise SystemExit(f"Error: {exc}") from exc
