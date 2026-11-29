---
name: paper-orchestra
description: >-
  Draft a LaTeX article (.tex only) from an idea note, an experimental log and
  the project's own figures with google-research/paper-orchestra, run through
  the local or cluster Claude Code CLI (default claude-opus-5-5, no Gemini
  key). Use when the user asks for an automated first draft or a
  PaperOrchestra run for a paper project. Never generates images. Output then
  goes through the scientific-writing self-review and the deslop skill.
---

# PaperOrchestra with Claude Code

[PaperOrchestra](https://github.com/google-research/paper-orchestra) (Apache-2.0)
chains five agents: outline, literature review, section writing, content
refinement and LaTeX compilation. This skill installs it with `uv`, routes every
model call to `claude -p` and disables image generation.

| Use | Do not use |
| --- | --- |
| First draft of a LaTeX article from notes, results and figures | Quarto, Word or Markdown manuscripts |
| Redrafting sections of a `.tex` project in a separate folder | Editing the user's `.tex` in place |

## Hard rules

- **No AI images.** Never pass `--use_plotting`; `run.sh` refuses it and the
  patch makes image generation raise. Figures come only from the project
  (R or TikZ, per the `scientific-figures` rule, steps 1 and 2; its step 3 does not apply).
- **Targets `.tex` only.** The output is a new folder; the user merges by hand.
- **Integrity.** The idea note and log hold only real results from the
  project. Every `\cite` in the output must resolve to an entry in the
  generated `references.bib` that was verified on Semantic Scholar; check
  them before merging (see Post-run).

## 1. Install (once per machine)

```bash
bash "${AGENT_BUNDLE_ROOT:-$HOME/.claude}/skills/paper-orchestra/scripts/install.sh"
```

Clones to `~/tools/paper-orchestra` (`PAPER_ORCHESTRA_HOME` overrides), makes a
Python 3.11 venv with `uv`, installs `requirements.txt` and applies
`patch_backend.py`. Needs `git`, `uv`, `claude` (logged in), `pdflatex`,
`bibtex`. On the MMG cluster run the same command as `bastienc`.
`SEMANTIC_SCHOLAR_API_KEY` is optional (higher rate limit).

## 2. Prepare inputs in the project

Create `<project>/paper-orchestra/` (add it to `.gitignore` if outputs should
stay out of git):

```text
paper-orchestra/
  raw_materials/
    idea_sparse.md          # problem, method, contribution (references/inputs.md)
    experimental_log.md     # setup, real numbers, tables
    figures/                # PDF/PNG made by the project's scripts
      info.json             # [{"name": "fig1.png", "caption": "..."}]
  template/
    template.tex            # project preamble + section marker blocks
    guidelines.md           # venue rules: page limit, anonymity, style
    *.sty *.cls *.bst       # anything template.tex needs
```

Build `template.tex` from the project's main `.tex`: keep the preamble, title
and authors; replace each section body with the marker pair used upstream,
for example

```latex
\section{Introduction}
\label{sec:intro}
%%%%%%%%% INTRODUCTION %%%%%%%%%
Introduction here.
%%%%%%%%% INTRODUCTION %%%%%%%%%
```

Use `~/tools/paper-orchestra/templates/cvpr2025/template.tex` as the model.
End with `\bibliography{references}`. Write `guidelines.md` from the
**current** author instructions of the target venue (scientific-writing rule).
Upstream compiles with `pdflatex`; LuaLaTeX-only preambles need a pdfLaTeX
variant here.

## 3. Run

```bash
bash ~/.claude/skills/paper-orchestra/scripts/run.sh <project> [--cutoff YYYY-MM] [--model claude-opus-5-5]
bash ~/.claude/skills/paper-orchestra/scripts/run.sh <project> --remote bastienc@<mmg-host>
```

Long run (many Opus calls, tens of minutes to hours); start it in the
background and follow `out-*/run.log`. `--cutoff` bounds the literature search
date. Each Claude call gets only the Read tool, plus WebSearch and WebFetch
for literature discovery; hooks and MCP servers are off.

Outputs in `<project>/paper-orchestra/out-YYYY-MM-DD/`: `final_paper.pdf`,
`content_refinement_workdir/final_refined_paper.tex`, `references.bib`,
`outline.json`, `literature_agent_output/citation_map.json`, `run.log`.

## 4. Post-run (mandatory before merging)

1. **Citations:** every `\cite` key exists in the output `references.bib`;
   spot-check titles and years against `citation_map.json`. Remove anything
   unverifiable. Never invent replacements.
2. **Numbers:** every number in the text appears in `experimental_log.md`.
3. **Self-review** per the `scientific-writing` rule (claims vs evidence,
   baselines, uncertainty, structure, venue limits).
4. **Prose:** invoke the `deslop` skill on the refined `.tex`; leave maths,
   `\cite{}`, `\ref{}` and tables untouched.
5. Report to the user what was generated, what was removed, and what they
   must check; the merge into the project `.tex` is theirs.

## Configuration

| Variable | Default | Effect |
| --- | --- | --- |
| `PO_CLAUDE_MODEL` | `claude-opus-5-5` | Model for every agent |
| `PO_CLAUDE_BIN` | `claude` | CLI path |
| `PO_CLAUDE_MAX_TURNS` | `40` | Tool turns per call |
| `PO_CLAUDE_TIMEOUT` | `1800` | Seconds per call |
| `PAPER_ORCHESTRA_HOME` | `~/tools/paper-orchestra` | Clone location |

Limits: Claude usage counts against the logged-in plan; the patched clone
does not `git pull` cleanly, so reinstall with a fresh clone to update.
