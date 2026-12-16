# Raster → SVG (per repository)

Optional paths for **compositing** raster panels into LaTeX or poster figures.
Not for ggplot data plots (`svglite`) or measurement evidence (micrographs,
gels, maps).

Store artefacts under `assets/figures/<stem>/`: source raster, `output.svg`,
optional PDF, and `method.txt` (`vtracer`, `local-unlimited-svg`,
`claude-redraw`, or `hf-space`).

## Order of methods

1. **Flat colour or B/W line art** — `./bootstrap-trace.sh`, then VTracer, or
   Inkscape Trace Bitmap (Potrace) for monochrome.
2. **Semantic redraw** — local GPU (`infer_hf.py`), else Claude (prompt in
   `claude-svg-prompt.txt`), else [HF Space ZeroGPU](https://huggingface.co/spaces/akhaliq/Unlimited-SVG-ZeroGPU)
   for **non-confidential** images only.

After any SVG: validate in Inkscape, edit if needed, then:

```bash
inkscape path/to/output.svg --export-text-to-path --export-type=pdf -o path/to/output.pdf
```

## Classical trace (CPU, any machine)

```bash
./scripts/unlimited-svg/bootstrap-trace.sh
.venv-svg-trace/bin/python scripts/unlimited-svg/trace_vtracer.py path/to/input.png \
  -o assets/figures/<stem>/output.svg
```

## Unlimited-SVG (NVIDIA GPU, BF16, x86-64 Linux)

```bash
./scripts/unlimited-svg/bootstrap.sh
CUDA_VISIBLE_DEVICES=0 .venv-svg-hf/bin/python scripts/unlimited-svg/infer_hf.py \
  path/to/input.png -o assets/figures/<stem>/output.svg
```

First run downloads weights into the Hugging Face cache (~3B parameters).

### Temperature (model card)

- CAD, diagrams, charts: greedy / low temperature (0–0.3).
- Natural photos: higher sampling (0.5–0.8) if you enable `do_sample` in
  `infer_hf.py`.

## Claude multimodal fallback

Attach the raster in Cursor, Claude Code (laptop or Remote-SSH), or
[claude.ai](https://claude.ai). Paste `claude-svg-prompt.txt`. Save the reply
as `output.svg`, validate XML, write `method.txt` with `claude-redraw`. Uses
your Anthropic subscription; follow institutional policy on unpublished images.

## Licence

Confirm the licence on the [Hugging Face model card](https://huggingface.co/baidu/Unlimited-SVG).
Cite [arXiv:2612.24780](https://arxiv.org/abs/2612.24780) in Methods or
Acknowledgements when vectorisation is material to the figure pipeline.

## Bootstrap from ubuntu-genesis bundle

```bash
/path/to/ubuntu-genesis/Config/.cursor/code-knowledge/scripts/bootstrap-unlimited-svg.sh
```