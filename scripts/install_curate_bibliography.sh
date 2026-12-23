#!/usr/bin/env bash
# Deploy the bibliography tools to ~/.local/share/curate_bibliography
# and point ~/.cursor and ~/.claude at that directory.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AGENT_BUNDLE_ROOT="${AGENT_BUNDLE_ROOT:-${ROOT}/Config/.cursor}"
"${AGENT_BUNDLE_ROOT}/agent-sync/agent-sync.sh" install-user
