from __future__ import annotations

from pathlib import Path

from app.asr.elevenlabs_backend import ElevenLabsBackend
from app.asr.finetuned_whisper_backend import FineTunedWhisperBackend
from app.asr.whisperx_backend import WhisperXBackend
from app.config import Settings
from app.subtitles import build_segments, save_json, write_srt
from app.translator import IdentityTranslator, LocalNLLBTranslator
from app.video import VIDEO_EXTENSIONS, burn_srt_into_video, extract_audio_to_wav

try:
    from tqdm.auto import tqdm
except Exception:  # pragma: no cover
    tqdm = None


class SubtitlePipeline:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.settings.ensure_dirs()

    def _build_asr(self):
        if self.settings.asr_backend == "whisperx":
            return WhisperXBackend(self.settings)
        if self.settings.asr_backend == "elevenlabs":
            return ElevenLabsBackend(self.settings)
        if self.settings.asr_backend == "finetuned_whisper":
            return FineTunedWhisperBackend(self.settings)
        raise ValueError(f"Unsupported ASR backend: {self.settings.asr_backend}")

    def _build_translator(self):
        if self.settings.enable_translation:
            return LocalNLLBTranslator(self.settings)
        return IdentityTranslator()

    def run_one(self, media_file: Path) -> None:
        stage_names = [
            "extract_audio",
            "asr_transcribe",
            "save_raw_json",
            "translate",
            "build_segments",
            "write_srt",
        ]
        if self.settings.burn_subtitles and media_file.suffix.lower() in VIDEO_EXTENSIONS:
            stage_names.append("burn_subtitles")

        stage_bar = (
            tqdm(total=len(stage_names), desc=media_file.name, unit="stage", leave=False)
            if tqdm
            else None
        )

        def _start_stage(name: str) -> None:
            if stage_bar:
                stage_bar.set_postfix_str(name)

        def _advance_stage(name: str) -> None:
            if stage_bar:
                stage_bar.update(1)

        try:
            job_dir = self.settings.output_dir / media_file.stem
            job_dir.mkdir(parents=True, exist_ok=True)

            audio_wav = job_dir / f"{media_file.stem}.wav"
            raw_json = job_dir / "raw_result.json"
            ja_srt = job_dir / "subtitles.ja.srt"
            zh_srt = job_dir / "subtitles.zh.srt"
            hardsub_mp4 = job_dir / f"{media_file.stem}.zh.hardsub.mp4"

            _start_stage("extract_audio")
            extract_audio_to_wav(media_file, audio_wav)
            _advance_stage("extract_audio")

            _start_stage("asr_transcribe")
            asr = self._build_asr()
            try:
                asr_result = asr.transcribe(audio_wav)
            finally:
                asr.close()
            _advance_stage("asr_transcribe")

            _start_stage("save_raw_json")
            save_json(asr_result, raw_json)
            _advance_stage("save_raw_json")

            raw_texts = [
                str(seg.get("text", "")).strip()
                for seg in asr_result.get("segments", [])
            ]

            _start_stage("translate")
            translator = self._build_translator()
            zh_texts = translator.translate_many(raw_texts)
            _advance_stage("translate")

            _start_stage("build_segments")
            segments = build_segments(asr_result, zh_texts)
            _advance_stage("build_segments")

            _start_stage("write_srt")
            write_srt(segments, ja_srt, language="ja")
            write_srt(segments, zh_srt, language="zh")
            _advance_stage("write_srt")

            if self.settings.burn_subtitles and media_file.suffix.lower() in VIDEO_EXTENSIONS:
                _start_stage("burn_subtitles")
                burn_srt_into_video(
                    input_video=media_file,
                    subtitle_srt=zh_srt,
                    output_video=hardsub_mp4,
                    font_name=self.settings.font_name,
                    font_size=self.settings.font_size,
                    crf=self.settings.crf,
                    preset=self.settings.preset,
                )
                _advance_stage("burn_subtitles")
        finally:
            if stage_bar:
                stage_bar.close()

    def run_many(self, input_path: Path) -> None:
        if not input_path.exists():
            raise FileNotFoundError(f"Input path does not exist: {input_path}")

        if input_path.is_file():
            self.run_one(input_path)
            return

        media_files = sorted(
            [p for p in input_path.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS]
        )
        if not media_files:
            raise ValueError(f"No supported media files found in: {input_path}")

        if tqdm:
            for media_file in tqdm(media_files, desc="videos", unit="file"):
                self.run_one(media_file)
            return

        for media_file in media_files:
            self.run_one(media_file)
