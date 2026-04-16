# jp2zh-subtitle-suite

## 0. Prerequisite: install FFmpeg

macOS:

```bash
brew install ffmpeg
```

Windows (PowerShell):

```powershell
winget install Gyan.FFmpeg
```

## 1. Setup for macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
pip install -e .
```

## 1-2. Setup for Windows (PowerShell)

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -e .
```

## 2. Copy env

```bash
cp .env.example .env
```

Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

## 2-2. One-click switch translation model

```bash
# Show current translation model
scripts/switch_translation_model.sh --show

# Presets
scripts/switch_translation_model.sh nllb-600m
scripts/switch_translation_model.sh nllb-1.3b
scripts/switch_translation_model.sh nllb-3.3b

# Custom model id (optional third arg = batch size)
scripts/switch_translation_model.sh custom facebook/nllb-200-distilled-1.3B 1
```

## 3. Put videos into input/

Examples:

* input/sample_01.mp4
* input/sample_02.mp4

## 4. Dev mode (fast preview)

```bash
jp2zhsubs --input input/sample_01.mp4 --asr-backend whisperx --model small --no-burn
```

If you encounter `Weights only load failed` from pyannote/PyTorch, use:

```bash
jp2zhsubs --input input/sample_01.mp4 --asr-backend whisperx --model small --vad-method silero --no-burn
```

## 5. Prod mode (better quality)

```bash
jp2zhsubs --input input/sample_01.mp4 --asr-backend whisperx --model medium --burn
```

## 6. ElevenLabs mode

```bash
jp2zhsubs --input input/sample_01.mp4 --asr-backend elevenlabs --no-burn
```

## 7. Fine-tuned Whisper mode

```bash
jp2zhsubs --input input/sample_01.mp4 --asr-backend finetuned_whisper --no-burn
```

## Output files

For each video, outputs are written to:

```text
output/<video_name>/
  raw_result.json
  subtitles.ja.srt
  subtitles.zh.srt
  <video_name>.zh.hardsub.mp4
```

## Cache files explained (based on your current `cache/` folder)

- `cache/hf/`: Hugging Face generic cache root (currently no files yet).
- `cache/translation/`: translation model cache root (currently no files yet).
- `cache/whisperx/`: WhisperX-related cache root.
- `cache/whisperx/.locks/`: download lock directory to prevent concurrent model corruption.
- `cache/whisperx/.locks/models--Systran--faster-whisper-small/*.lock`: lock files created while downloading/checking Whisper small model assets.
- `cache/whisperx/matplotlib/`: Matplotlib runtime cache used by dependencies.
- `cache/whisperx/matplotlib/fontlist-v390.json`: generated font index for text rendering/font lookup.
- `cache/whisperx/models--Systran--faster-whisper-small/`: Hugging Face cache namespace for `Systran/faster-whisper-small`.
- `cache/whisperx/models--Systran--faster-whisper-small/refs/main`: points to the active snapshot revision.
- `cache/whisperx/models--Systran--faster-whisper-small/blobs/*`: deduplicated model binary/tokenizer blob storage.
- `cache/whisperx/models--Systran--faster-whisper-small/snapshots/536b.../config.json`: model config.
- `cache/whisperx/models--Systran--faster-whisper-small/snapshots/536b.../model.bin`: Whisper model weights.
- `cache/whisperx/models--Systran--faster-whisper-small/snapshots/536b.../tokenizer.json`: tokenizer config/data.
- `cache/whisperx/models--Systran--faster-whisper-small/snapshots/536b.../vocabulary.txt`: tokenizer vocabulary.
- `cache/whisperx/torch_hub/`: Torch Hub cache root used by Silero VAD.
- `cache/whisperx/torch_hub/snakers4_silero-vad_master/`: downloaded Silero VAD repository snapshot (contains upstream `README`, `hubconf.py`, `src/`, `examples/`, `tests/` etc.).
- `cache/whisperx/torch_hub/trusted_list`: Torch Hub trusted repo list metadata.

## Project structure explained (all major files)

### Root-level files and folders

- `.codox/`: project-local Codex notes folder.
- `.codox/agent.md`: agent collaboration notes/instructions for this repo.
- `.env`: your active runtime configuration.
- `.env.example`: template config to copy from.
- `.gitignore`: ignore rules for cache/output/venv/temp files.
- `.venv/`: Python virtual environment root.
- `.venv/bin/`: executables inside venv (`python`, `pip`, `jp2zhsubs`, and tool scripts).
- `.venv/lib/`: installed Python packages.
- `.venv/pyvenv.cfg`: venv metadata and base interpreter info.
- `README.md`: main project documentation.
- `使用步驟.md`: Chinese quick-start and settings guide.
- `pyproject.toml`: package metadata, dependencies, entry point, setuptools config.
- `input/`: input media folder.
- `input/videos_010119-826.mp4`: your current test source video.
- `output/`: output root folder.
- `output/videos_010119-826/`: output job folder for the above video.
- `output/videos_010119-826/videos_010119-826.wav`: extracted mono 16k wav (intermediate artifact).
- `cache/`: model/runtime cache root.
- `scripts/`: convenience shell scripts for setup/dev/prod runs.
- `scripts/setup_mac.sh`: create venv and install package in editable mode.
- `scripts/run_dev.sh`: dev preset (`small`, `no-burn`).
- `scripts/run_prod.sh`: prod preset (`medium`, `burn`).
- `scripts/switch_translation_model.sh`: one-click translation model switcher (updates `.env`).
- `jp2zh_subtitle_suite.egg-info/`: editable install metadata generated by setuptools/pip.
- `jp2zh_subtitle_suite.egg-info/PKG-INFO`: package metadata snapshot.
- `jp2zh_subtitle_suite.egg-info/SOURCES.txt`: packaged source file list.
- `jp2zh_subtitle_suite.egg-info/dependency_links.txt`: dependency link metadata.
- `jp2zh_subtitle_suite.egg-info/entry_points.txt`: CLI entry point mapping (`jp2zhsubs`).
- `jp2zh_subtitle_suite.egg-info/requires.txt`: resolved dependency list.
- `jp2zh_subtitle_suite.egg-info/top_level.txt`: top-level import package names.

### `app/` source code

- `app/__init__.py`: package marker.
- `app/cli.py`: command-line argument parsing and pipeline start.
- `app/config.py`: environment loading and strongly-typed settings.
- `app/pipeline.py`: end-to-end orchestration (extract audio -> ASR -> translate -> SRT -> optional burn).
- `app/schemas.py`: shared dataclass schema (`SubtitleSegment`).
- `app/subtitles.py`: JSON export, time formatting, segment assembly, SRT writing.
- `app/translator.py`: translation backends (`Identity` and local NLLB).
- `app/video.py`: ffmpeg command execution, audio extraction, hard-sub rendering.

### `app/asr/` backends

- `app/asr/__init__.py`: package marker.
- `app/asr/base.py`: ASR backend interface/abstract class.
- `app/asr/whisperx_backend.py`: WhisperX backend with VAD/alignment integration and cache path setup.
- `app/asr/elevenlabs_backend.py`: ElevenLabs speech-to-text API backend.
- `app/asr/finetuned_whisper_backend.py`: fine-tuned Whisper inference backend via transformers pipeline.

### `app/utils/`

- `app/utils/__init__.py`: package marker.
- `app/utils/logging_utils.py`: logging format/level helper.
- `app/utils/text_utils.py`: text normalization helper utilities.

## Suggested workflow

1. First run `small` to verify pipeline works.
2. Then run `medium` for final output.
3. Review `subtitles.ja.srt` and `subtitles.zh.srt`.
4. If okay, keep the hard-sub video.
