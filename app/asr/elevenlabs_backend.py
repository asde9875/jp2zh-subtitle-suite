from __future__ import annotations

from pathlib import Path
from typing import Any

import requests

from app.asr.base import BaseASRBackend
from app.config import Settings


class ElevenLabsBackend(BaseASRBackend):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.api_key = settings.elevenlabs_api_key
        self.model_id = settings.elevenlabs_model_id
        self.base_url = "https://api.elevenlabs.io/v1/speech-to-text"

    def transcribe(self, audio_file: Path) -> dict[str, Any]:
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY is required")

        with audio_file.open("rb") as f:
            files = {
                "file": (audio_file.name, f, "audio/wav"),
            }
            data = {
                "model_id": self.model_id,
                "tag_audio_events": "true",
                "language_code": "ja",
                "diarize": str(self.settings.elevenlabs_enable_diarization).lower(),
            }
            headers = {
                "xi-api-key": self.api_key,
            }

            resp = requests.post(
                f"{self.base_url}/convert",
                headers=headers,
                data=data,
                files=files,
                timeout=300,
            )
            resp.raise_for_status()
            raw = resp.json()

        segments = []
        words = raw.get("words", [])
        current_text = raw.get("text", "").strip()

        if current_text:
            start = float(words[0]["start"]) if words else 0.0
            end = float(words[-1]["end"]) if words else 0.0
            segments.append({
                "id": 0,
                "start": start,
                "end": end,
                "text": current_text,
                "words": words,
            })

        return {
            "language": raw.get("language_code", "ja"),
            "segments": segments,
            "raw_vendor_response": raw,
        }

    def close(self) -> None:
        return
