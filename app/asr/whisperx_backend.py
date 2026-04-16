from __future__ import annotations

import gc
import os
from pathlib import Path
from typing import Any

import torch
import whisperx

from app.asr.base import BaseASRBackend
from app.config import Settings


class WhisperXBackend(BaseASRBackend):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        torch_home = self.settings.model_cache_dir / "whisperx" / "torch_hub"
        mpl_config = self.settings.model_cache_dir / "whisperx" / "matplotlib"
        torch_home.mkdir(parents=True, exist_ok=True)
        mpl_config.mkdir(parents=True, exist_ok=True)

        os.environ.setdefault("TORCH_HOME", str(torch_home))
        os.environ.setdefault("MPLCONFIGDIR", str(mpl_config))
        torch.hub.set_dir(str(torch_home))

        self.model = whisperx.load_model(
            self.settings.whisper_model,
            self.settings.device,
            compute_type=self.settings.compute_type,
            vad_method=self.settings.vad_method,
            download_root=str(self.settings.model_cache_dir / "whisperx"),
        )

    def transcribe(self, audio_file: Path) -> dict[str, Any]:
        audio = whisperx.load_audio(str(audio_file))

        result = self.model.transcribe(
            audio,
            batch_size=self.settings.batch_size,
            language=self.settings.language,
            chunk_size=self.settings.chunk_size,
        )

        language_code = result.get("language") or self.settings.language

        model_a, metadata = whisperx.load_align_model(
            language_code=language_code,
            device=self.settings.device,
            model_dir=str(self.settings.model_cache_dir / "whisperx"),
        )

        aligned_result = whisperx.align(
            result["segments"],
            model_a,
            metadata,
            audio,
            self.settings.device,
            return_char_alignments=False,
        )

        del model_a
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        return aligned_result

    def close(self) -> None:
        del self.model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
