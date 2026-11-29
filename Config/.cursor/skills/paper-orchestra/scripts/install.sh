#!/usr/bin/env bash
# Install PaperOrchestra with uv and patch it to use Claude Code (no Gemini key).
# Idempotent. Usage: install.sh   (PAPER_ORCHESTRA_HOME overrides the location)
set -euo pipefail

PO_HOME="${PAPER_ORCHESTRA_HOME:-$HOME/tools/paper-orchestra}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

for bin in git uv claude pdflatex bibtex; do
  command -v "$bin" >/dev/null || { echo "missing: $bin" >&2; exit 1; }
done

if [[ -d "$PO_HOME/.git" ]]; then
  git -C "$PO_HOME" pull --ff-only || echo "warn: could not update $PO_HOME (local patch); keeping it" >&2
else
  git clone --depth 1 https://github.com/google-research/paper-orchestra "$PO_HOME"
fi

cd "$PO_HOME"
[[ -d .venv ]] || uv venv --python 3.11
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python "$HERE/patch_backend.py" "$PO_HOME"

claude --version
echo "PaperOrchestra ready at $PO_HOME (backend: Claude Code)"
