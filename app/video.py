from __future__ import annotations

import shlex
import shutil
import subprocess
from pathlib import Path


VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".avi", ".webm"}


def _resolve_ffmpeg_binary() -> str | None:
    found = shutil.which("ffmpeg")
    if found:
        return found

    fallback_paths = [
        "/opt/homebrew/bin/ffmpeg",  # Apple Silicon default
        "/usr/local/bin/ffmpeg",     # Intel/Homebrew default
    ]
    for path in fallback_paths:
        if Path(path).exists():
            return path
    return None


def run_cmd(cmd: list[str]) -> None:
    if not cmd:
        raise ValueError("Empty command is not allowed")

    if cmd[0] == "ffmpeg":
        ffmpeg_bin = _resolve_ffmpeg_binary()
        if not ffmpeg_bin:
            raise RuntimeError(
                "ffmpeg is not installed or not in PATH. "
                "Install it first (macOS: `brew install ffmpeg`; Windows: `winget install Gyan.FFmpeg`)."
            )
        cmd = [ffmpeg_bin, *cmd[1:]]

    try:
        subprocess.run(cmd, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Command not found: {cmd[0]}") from exc
    except subprocess.CalledProcessError as exc:
        cmd_str = shlex.join(cmd)
        raise RuntimeError(f"Command failed with exit code {exc.returncode}: {cmd_str}") from exc


def extract_audio_to_wav(input_media: Path, output_wav: Path) -> Path:
    output_wav.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(input_media),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        str(output_wav),
    ]
    run_cmd(cmd)
    return output_wav


def _escape_subtitle_path_for_ffmpeg(path: Path) -> str:
    s = path.resolve().as_posix()
    s = s.replace("\\", "/")
    s = s.replace(":", r"\:")
    s = s.replace("'", r"\'")
    s = s.replace(",", r"\,")
    s = s.replace("[", r"\[")
    s = s.replace("]", r"\]")
    return s


def burn_srt_into_video(
    input_video: Path,
    subtitle_srt: Path,
    output_video: Path,
    font_name: str,
    font_size: int,
    crf: int,
    preset: str,
) -> Path:
    output_video.parent.mkdir(parents=True, exist_ok=True)

    escaped_srt = _escape_subtitle_path_for_ffmpeg(subtitle_srt)
    vf = (
        f"subtitles='{escaped_srt}':"
        f"force_style='FontName={font_name},FontSize={font_size},"
        "Outline=1,Shadow=0,MarginV=20'"
    )

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(input_video),
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        preset,
        "-crf",
        str(crf),
        "-c:a",
        "copy",
        str(output_video),
    ]
    run_cmd(cmd)
    return output_video
