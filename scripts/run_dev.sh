#!/usr/bin/env bash
set -e

source .venv/bin/activate
jp2zhsubs --input input/ --asr-backend whisperx --model small --no-burn
