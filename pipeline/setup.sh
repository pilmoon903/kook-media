#!/bin/bash
# one-time setup per fresh session (fonts, TTS model, python deps)
set -e
dpkg -s fonts-noto-cjk >/dev/null 2>&1 || (sudo apt-get update -qq && sudo apt-get install -y -qq fonts-noto-cjk fonts-noto-color-emoji >/dev/null)
python3 -c "import kokoro_onnx, soundfile" 2>/dev/null || pip install -q kokoro-onnx soundfile
mkdir -p /tmp/tts
[ -s /tmp/tts/kokoro.onnx ] || curl -sL -o /tmp/tts/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s /tmp/tts/voices.bin ] || curl -sL -o /tmp/tts/voices.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
which google-chrome >/dev/null && which ffmpeg >/dev/null && node -e "require('playwright')" && echo SETUP_OK
