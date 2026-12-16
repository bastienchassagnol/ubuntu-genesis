#!/usr/bin/env bash
# VTracer classical trace: CPU-only venv. Run from repository root.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$ROOT"

if ! command -v uv >/dev/null 2>&1; then
  echo "error: uv not on PATH" >&2
  exit 1
fi

uv venv .venv-svg-trace --python 3.12
uv pip install --python .venv-svg-trace/bin/python 'vtracer==1.0.0'

echo "Ready: .venv-svg-trace/bin/python scripts/unlimited-svg/trace_vtracer.py path/to/input.png -o assets/figures/<stem>/output.svg"