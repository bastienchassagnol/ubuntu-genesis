#!/usr/bin/env bash
# Copy unlimited-svg scripts into a target git repo and extend .gitignore.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE_DIR="${SCRIPT_DIR}/../templates/unlimited-svg"
ROOT="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
DEST="${ROOT}/scripts/unlimited-svg"

if [[ ! -d "$TEMPLATE_DIR" ]]; then
  echo "error: missing template at $TEMPLATE_DIR" >&2
  exit 1
fi

mkdir -p "$DEST"
cp -a "${TEMPLATE_DIR}/." "$DEST/"
chmod +x "${DEST}"/*.sh 2>/dev/null || true
chmod +x "${DEST}"/*.py 2>/dev/null || true

GITIGNORE="${ROOT}/.gitignore"
touch "$GITIGNORE"
append_ignores() {
  local line="$1"
  if ! grep -qxF "$line" "$GITIGNORE" 2>/dev/null; then
    echo "$line" >> "$GITIGNORE"
    echo "Appended $line to .gitignore"
  fi
}

append_ignores ".venv-svg-hf/"
append_ignores ".venv-svg-trace/"

echo "Installed scripts under $DEST"