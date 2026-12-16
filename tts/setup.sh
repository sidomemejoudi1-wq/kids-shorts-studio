#!/usr/bin/env bash
# Installs Kokoro TTS (English voices) and downloads its model files from GitHub releases.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv venv
venv/bin/pip install -q kokoro-onnx soundfile scipy
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f kokoro-v1.0.fp16.onnx ] || curl -sSLO "$base/kokoro-v1.0.fp16.onnx"
[ -f voices-v1.0.bin ] || curl -sSLO "$base/voices-v1.0.bin"
echo "ok"
