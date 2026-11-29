---
name: bioinformatics
description: >-
  Transcriptomics (bulk, single-cell, spatial) and proteomics analysis starting
  from counts or intensities: R/Bioconductor first (DESeq2, edgeR, limma, OSCA,
  SpatialExperiment, QFeatures, clusterProfiler, biomaRt, CELLxGENE Census),
  Python only for deep-learning models (scvi-tools, scANVI) and RNA velocity
  (scVelo), AnnData/Zarr interop between R and Python. Routes to references/.
---

# Bioinformatics: references

Adapted from the bioinformatics guides of
[K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills)
(bulk-rnaseq and pathway-enrichment MIT; scvi-tools, scVelo and AnnData
BSD-3-Clause), rewritten for R. Read only the file you need.

| Read when | File |
| --- | --- |
| Bulk RNA-seq counts to differential expression | `references/bulk-rnaseq.md` |
| Single-cell counts: QC, clustering, annotation, pseudobulk DE | `references/single-cell.md` |
| Spatial transcriptomics | `references/spatial.md` |
| Proteomics intensities (MaxQuant, DIA-NN) | `references/proteomics.md` |
| ORA, GSEA with clusterProfiler | `references/enrichment.md` |
| Gene ID mapping and annotation versions | `references/annotation.md` |
| Reference cells from CELLxGENE Census | `references/census.md` |
| Moving objects between R and Python (H5AD, Zarr) | `references/interop-anndata-zarr.md` |
| Integration and label transfer (scVI, scANVI), Python | `references/scvi-tools.md` |
| RNA velocity, Python | `references/scvelo.md` |

## Shared rules

- **Start from counts.** Alignment and quantification are done upstream; record
  the tool, version and reference (genome, annotation release) in the codebook.
  Proteomics starts from the search engine's intensity table.
- **The replicate is the biological sample.** Condition-level tests use samples
  (pseudobulk for single-cell and spatial), never cells or spots as replicates.
- **Design first.** Write the design matrix and check that batch is not
  confounded with condition before fitting (`statistical-modelling` rule).
- **R by default.** Python only when the method is a deep-learning model or has
  no R equivalent (scvi-tools, scANVI, scVelo). Python environments use `uv`
  with pinned versions (`python-development` rule).
- **Multiplicity.** Exploratory omics control the FDR (Benjamini–Hochberg or
  IHW); see the `statistical-modelling` rule.
- **Reproducibility.** Pin package versions (`renv` or Bioconductor release),
  set seeds, and end reports with `sessionInfo()`.
- **Figures.** Volcano, MA, heatmaps and enrichment plots follow the
  `data-visualisation` skill (`differential-expression.md`,
  `enrichment-plots.md`, `latent-projection.md`).
- **Never** invent gene sets, thresholds or results; report the counts of
  tested, significant and filtered features.
