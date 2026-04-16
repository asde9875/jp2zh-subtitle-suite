from __future__ import annotations

from pathlib import Path
from typing import Any

import torch
from transformers import pipeline

from app.asr.base import BaseASRBackend
from app.config import Settings


class FineTunedWhisperBackend(BaseASRBackend):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

        device = -1
        if settings.finetuned_device != "cpu" and torch.cuda.is_available():
            device = 0

        self.pipe = pipeline(
            task="automatic-speech-recognition",
            model=settings.finetuned_model_id,
            device=device,
        )

    def transcribe(self, audio_file: Path) -> dict[str, Any]:
        result = self.pipe(str(audio_file))
        text = result["text"].strip()

        return {
            "language": "zh",
            "segments": [
                {
                    "id": 0,
                    "start": 0.0,
                    "end": 0.0,
                    "text": text,
                }
            ],
        }

    def close(self) -> None:
        return
