#!/bin/bash
# Installs everything a fresh machine needs. Run from the repo root.
set -e
mkdir -p work/data; cd work/data
pip install --break-system-packages -q skia-python kokoro-onnx soundfile numpy 2>&1 | grep -v -i warning || true
[ -d package ] || { npm pack world-atlas@2 >/dev/null 2>&1; tar xzf world-atlas-*.tgz; }
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in voices-v1.0.bin kokoro-v1.0.onnx; do [ -s $f ] || { curl -fsSL -o $f.part $B/$f && mv $f.part $f; }; done
ls -la; which ffmpeg
