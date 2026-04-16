# agent.md

這個檔案給在此專案協作的 AI/開發者快速參考。

## 專案目標
- 日文影片語音辨識（WhisperX）
- 產出 `subtitles.ja.srt` 與 `subtitles.zh.srt`
- 可選擇燒錄中文字幕回影片

## 開發模式
- 優先使用 CPU-safe 設定（Mac Apple Silicon / Intel）
- 先跑 `small + no-burn` 驗證流程
- 確認字幕後再跑 `medium + burn`

## 常用指令
```bash
source .venv/bin/activate
jp2zhsubs --input input/sample_01.mp4 --asr-backend whisperx --model small --no-burn
jp2zhsubs --input input/sample_01.mp4 --asr-backend whisperx --model medium --burn
```
