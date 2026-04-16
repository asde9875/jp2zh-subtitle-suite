from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _to_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass
class Settings:
    app_env: str = os.getenv("APP_ENV", "dev")
    output_dir: Path = Path(os.getenv("OUTPUT_DIR", "output"))
    model_cache_dir: Path = Path(os.getenv("MODEL_CACHE_DIR", "cache"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    language: str = os.getenv("LANGUAGE", "ja")
    asr_backend: str = os.getenv("ASR_BACKEND", "whisperx")

    device: str = os.getenv("DEVICE", "cpu")
    compute_type: str = os.getenv("COMPUTE_TYPE", "int8")
    whisper_model: str = os.getenv("WHISPER_MODEL", "medium")
    vad_method: str = os.getenv("VAD_METHOD", "silero")
    batch_size: int = int(os.getenv("BATCH_SIZE", "1"))
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "5"))
    enable_diarization: bool = _to_bool(os.getenv("ENABLE_DIARIZATION"), False)
    hf_token: str = os.getenv("HF_TOKEN", "")

    elevenlabs_api_key: str = os.getenv("ELEVENLABS_API_KEY", "")
    elevenlabs_model_id: str = os.getenv("ELEVENLABS_MODEL_ID", "scribe_v2")
    elevenlabs_enable_diarization: bool = _to_bool(
        os.getenv("ELEVENLABS_ENABLE_DIARIZATION"), False
    )

    finetuned_model_id: str = os.getenv(
        "FINETUNED_MODEL_ID", "Itbanque/whisper-ja-zh-base"
    )
    finetuned_device: str = os.getenv("FINETUNED_DEVICE", "cpu")

    enable_translation: bool = _to_bool(os.getenv("ENABLE_TRANSLATION"), True)
    translation_mode: str = os.getenv("TRANSLATION_MODE", "local_nllb")
    translation_model: str = os.getenv(
        "TRANSLATION_MODEL", "facebook/nllb-200-distilled-600M"
    )
    nllb_src_lang: str = os.getenv("NLLB_SRC_LANG", "jpn_Jpan")
    nllb_tgt_lang: str = os.getenv("NLLB_TGT_LANG", "zho_Hant")
    translation_device: str = os.getenv("TRANSLATION_DEVICE", "cpu")
    translation_batch_size: int = int(os.getenv("TRANSLATION_BATCH_SIZE", "2"))

    burn_subtitles: bool = _to_bool(os.getenv("BURN_SUBTITLES"), True)
    font_name: str = os.getenv("FONT_NAME", "Arial Unicode MS")
    font_size: int = int(os.getenv("FONT_SIZE", "18"))
    crf: int = int(os.getenv("CRF", "22"))
    preset: str = os.getenv("PRESET", "medium")

    def ensure_dirs(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.model_cache_dir.mkdir(parents=True, exist_ok=True)
        (self.model_cache_dir / "hf").mkdir(parents=True, exist_ok=True)
        (self.model_cache_dir / "whisperx").mkdir(parents=True, exist_ok=True)
        (self.model_cache_dir / "translation").mkdir(parents=True, exist_ok=True)
