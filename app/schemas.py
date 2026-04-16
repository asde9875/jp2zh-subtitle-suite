from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class SubtitleSegment:
    index: int
    start: float
    end: float
    text_ja: str
    text_zh: str
    speaker: Optional[str] = None
