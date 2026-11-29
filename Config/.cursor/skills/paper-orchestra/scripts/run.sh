#!/usr/bin/env bash
# Run PaperOrchestra on a LaTeX article project with Claude Code as the backend.
#
# Usage: run.sh <project_dir> [--cutoff YYYY-MM] [--model ID] [--remote user@host]
#
# Expects <project_dir>/paper-orchestra/ prepared as described in SKILL.md:
#   raw_materials/idea_sparse.md, raw_materials/experimental_log.md,
#   raw_materials/figures/ (+ info.json), template/template.tex, template/guidelines.md
# Writes <project_dir>/paper-orchestra/out-YYYY-MM-DD[-N]/ and never touches
# the project's own .tex files. No image generation: --use_plotting is refused.
set -euo pipefail

usage() { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 1; }
[[ $# -ge 1 ]] || usage
PROJECT="$(cd "$1" && pwd)"; shift
CUTOFF="$(date +%Y-%m)"
MODEL="${PO_CLAUDE_MODEL:-claude-opus-5-5}"
REMOTE=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --cutoff) CUTOFF="$2"; shift 2 ;;
    --model) MODEL="$2"; shift 2 ;;
    --remote) REMOTE="$2"; shift 2 ;;
    --use_plotting|--use-plotting)
      echo "refused: AI image generation is disabled in this skill" >&2; exit 2 ;;
    *) usage ;;
  esac
done
[[ "$MODEL" == claude-* ]] || { echo "model must be a Claude id, got $MODEL" >&2; exit 2; }

PO_DIR="$PROJECT/paper-orchestra"
RAW="$PO_DIR/raw_materials"
TPL="$PO_DIR/template"
for f in "$RAW/idea_sparse.md" "$RAW/experimental_log.md" "$TPL/template.tex" "$TPL/guidelines.md"; do
  [[ -s "$f" ]] || { echo "missing or empty: $f (see SKILL.md)" >&2; exit 1; }
done
compgen -G "$RAW/figures/*" >/dev/null || echo "warn: no figures in $RAW/figures" >&2
[[ -f "$RAW/figures/info.json" ]] || echo "warn: no figures/info.json; figures get no captions" >&2

OUT="$PO_DIR/out-$(date +%F)"
n=1; while [[ -e "$OUT" ]]; do n=$((n + 1)); OUT="$PO_DIR/out-$(date +%F)-$n"; done

ARGS=(--writer_model_name "$MODEL" --reflection_model_name "$MODEL" --research_cutoff "$CUTOFF")

if [[ -z "$REMOTE" ]]; then
  PO_HOME="${PAPER_ORCHESTRA_HOME:-$HOME/tools/paper-orchestra}"
  [[ -f "$PO_HOME/utils/claude_backend.py" ]] || { echo "run install.sh first" >&2; exit 1; }
  mkdir -p "$OUT"
  cd "$PO_HOME"
  PO_BACKEND=claude PO_CLAUDE_MODEL="$MODEL" .venv/bin/python paper_writing_cli.py \
    --raw_materials_dir "$RAW" --latex_template_dir "$TPL" --output_dir "$OUT" \
    "${ARGS[@]}" 2>&1 | tee "$OUT/run.log"
else
  # Remote: copy inputs, run there with the remote clone and claude, copy back.
  RJOB="paper-orchestra-jobs/$(basename "$PROJECT")-$(date +%s)"
  ssh "$REMOTE" "mkdir -p ~/$RJOB"
  rsync -a "$RAW" "$TPL" "$REMOTE:$RJOB/"
  # shellcheck disable=SC2029  # expand ARGS locally on purpose
  ssh "$REMOTE" "cd \${PAPER_ORCHESTRA_HOME:-~/tools/paper-orchestra} && \
    PO_BACKEND=claude PO_CLAUDE_MODEL='$MODEL' .venv/bin/python paper_writing_cli.py \
    --raw_materials_dir ~/$RJOB/raw_materials --latex_template_dir ~/$RJOB/template \
    --output_dir ~/$RJOB/out ${ARGS[*]} > ~/$RJOB/run.log 2>&1; tail -5 ~/$RJOB/run.log"
  mkdir -p "$OUT"
  rsync -a "$REMOTE:$RJOB/out/" "$OUT/"
  rsync -a "$REMOTE:$RJOB/run.log" "$OUT/"
fi

FINAL="$OUT/content_refinement_workdir"
echo "Output: $OUT"
[[ -f "$OUT/final_paper.pdf" ]] && echo "PDF: $OUT/final_paper.pdf" || echo "No final PDF: read $OUT/run.log" >&2
ls "$FINAL"/*.tex 2>/dev/null || true
