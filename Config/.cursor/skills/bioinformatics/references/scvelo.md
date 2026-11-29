# RNA velocity with scVelo (Python)

## Input requirement

Velocity needs **spliced and unspliced counts** per cell (`layers["spliced"]`,
`layers["unspliced"]`), produced at quantification time (alevin-fry USA mode,
STARsolo `Velocyto`, velocyto, kb-python `lamanno`). A plain gene count matrix
is not enough: if those layers do not exist, re-quantification is required, or
use a pseudotime method instead (`slingshot` or `TSCAN` in R).

## Environment

`uv` with pinned versions. Known breakages: the stochastic solver fails on
NumPy 2 in some releases, and pandas 3 breaks dynamical fitting; pin
`pandas<3` and test on a small object first. Read data with
`anndata`/`scanpy`, not `scv.read`.

## Workflow

```python
scv.pp.filter_and_normalize(adata, min_shared_counts=20, n_top_genes=2000)
sc.pp.pca(adata); sc.pp.neighbors(adata, n_pcs=30, n_neighbors=30)
scv.pp.moments(adata, n_pcs=None, n_neighbors=None)
scv.tl.recover_dynamics(adata, n_jobs=8)       # dynamical model
scv.tl.velocity(adata, mode="dynamical")
scv.tl.velocity_graph(adata)
scv.tl.velocity_confidence(adata)
scv.tl.latent_time(adata)
```

## Interpretation

- Arrows on an embedding are a projection, not observed movement or fate.
- Latent time is relative ordering, not hours.
- Velocity confidence is not calibrated uncertainty; check phase portraits of
  driver genes (`scv.pl.scatter`) before claiming a direction.
- Mixed lineages, steady-state populations and transcriptional bursts violate
  model assumptions; say so when they apply.
