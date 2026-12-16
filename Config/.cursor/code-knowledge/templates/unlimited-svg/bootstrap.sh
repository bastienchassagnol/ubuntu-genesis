#!/usr/bin/env bash
# Unlimited-SVG (baidu/Unlimited-SVG): GPU venv. Run from repository root.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$ROOT"

if ! command -v uv >/dev/null 2>&1; then
  echo "error: uv not on PATH" >&2
  exit 1
fi

uv venv .venv-svg-hf --python 3.12
uv pip install --python .venv-svg-hf/bin/python \
  torch==2.6.0 torchvision==0.21.0 transformers==4.46.3 tokenizers==0.20.3 \
  safetensors==0.8.0 pillow==13.0.0 einops==0.8.2 addict==2.4.0 \
  easydict==1.14 accelerate==1.16.0 requests==2.34.2 \
  huggingface_hub==0.36.0

echo "Ready: CUDA_VISIBLE_DEVICES=0 .venv-svg-hf/bin/python scripts/unlimited-svg/infer_hf.py path/to/input.png"