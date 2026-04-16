from __future__ import annotations

import json
from pathlib import Path

from app.schemas import SubtitleSegment


def save_json(data: dict, output_file: Path) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def seconds_to_srt_time(seconds: float) -> str:
    total_ms = int(round(seconds * 1000))
    hours = total_ms // 3_600_000
    total_ms %= 3_600_000
    minutes = total_ms // 60_000
    total_ms %= 60_000
    secs = total_ms // 1000
    millis = total_ms % 1000
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def wrap_zh_text(text: str, max_chars_per_line: int = 18) -> str:
    text = text.strip()
    if len(text) <= max_chars_per_line:
        return text

    lines = [
        text[i : i + max_chars_per_line]
        for i in range(0, len(text), max_chars_per_line)
    ]
    return "\n".join(lines[:2]) if len(lines) >= 2 else lines[0]


def build_segments(
    asr_result: dict,
    translated_texts: list[str],
) -> list[SubtitleSegment]:
    output: list[SubtitleSegment] = []
    raw_segments = asr_result.get("segments", [])

    for idx, seg in enumerate(raw_segments, start=1):
        start = float(seg.get("start", 0.0))
        end = float(seg.get("end", 0.0))
        text_ja = str(seg.get("text", "")).strip()
        text_zh = translated_texts[idx - 1].strip() if idx - 1 < len(translated_texts) else ""
        speaker = seg.get("speaker")

        if not text_ja:
            continue

        output.append(
            SubtitleSegment(
                index=idx,
                start=start,
                end=end,
                text_ja=text_ja,
                text_zh=text_zh,
                speaker=speaker,
            )
        )

    return output


def write_srt(
    segments: list[SubtitleSegment],
    output_file: Path,
    language: str = "zh",
    include_speaker: bool = False,
) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []

    for i, seg in enumerate(segments, start=1):
        if language == "ja":
            text = seg.text_ja
        else:
            text = wrap_zh_text(seg.text_zh)

        if include_speaker and seg.speaker:
            text = f"[{seg.speaker}] {text}"

        lines.append(str(i))
        lines.append(f"{seconds_to_srt_time(seg.start)} --> {seconds_to_srt_time(seg.end)}")
        lines.append(text)
        lines.append("")

    output_file.write_text("\n".join(lines), encoding="utf-8")
