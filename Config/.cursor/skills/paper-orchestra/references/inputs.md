# Writing the PaperOrchestra inputs

The agents write only what these files support. Weak inputs give padded,
speculative prose; fabricated inputs give a fabricated paper.

## `idea_sparse.md`

Half a page to two pages:

- **Problem:** what is unknown or broken, for whom, and why it matters.
- **Gap:** what existing methods miss; name the methods you know.
- **Approach:** the model, estimator or algorithm, with notation defined once.
- **Contribution:** two to four concrete claims the results support.
- **Scope:** what the paper does not claim.

## `experimental_log.md`

Facts only, copied from the project's outputs:

- Data: source, size, preprocessing, splits; simulation design (DGM, estimand,
  replications, seeds, Monte Carlo error) per the scientific-writing rule.
- Baselines and software versions.
- Results as Markdown tables with uncertainty (SE, CI, or Monte Carlo error).
- Negative or mixed results too: the refinement agent should not hide them.

Never add numbers that no script produced.

## `figures/info.json`

```json
[
  {"name": "fig1_bias.png", "caption": "Bias of each estimator by sample size; bars are 95% Monte Carlo intervals."}
]
```

`name` matches a file in `figures/`. Raster files (PNG, JPG) are also shown to
the model; PDFs are only referenced in LaTeX. Captions follow the
`data-visualisation` guidance.
