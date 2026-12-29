#!/bin/bash
# one-time setup per fresh session (fonts, TTS model, python deps)
set -e
dpkg -s fonts-noto-cjk >/dev/null 2>&1 || (sudo apt-get update -qq && sudo apt-get install -y -qq fonts-noto-cjk fonts-noto-color-emoji >/dev/null)
python3 -c "import kokoro_onnx, soundfile" 2>/dev/null || pip install -q kokoro-onnx soundfile
mkdir -p /tmp/tts
get() { # url file min_bytes: a cut-off download or an error page must not pass
  [ "$(stat -c %s "$2" 2>/dev/null || echo 0)" -ge "$3" ] && return
  curl -fsSL --retry 3 --retry-all-errors -o "$2.part" "$1"
  [ "$(stat -c %s "$2.part")" -ge "$3" ] || { echo "SETUP_FAILED short download $2"; exit 1; }
  mv "$2.part" "$2"
}
get https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx /tmp/tts/kokoro.onnx 320000000
get https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin /tmp/tts/voices.bin 28000000
which google-chrome >/dev/null && which ffmpeg >/dev/null && node -e "require('playwright')" && echo SETUP_OK
