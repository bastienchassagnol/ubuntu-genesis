# Spatial transcriptomics

Container: `SpatialExperiment` (counts in `assay`, coordinates in
`spatialCoords()`, images in `imgData()`). Read Visium output with
`SpatialExperiment::read10xVisium()`; other platforms with their Bioconductor
readers. See the [Best practices for spatial
transcriptomics](https://lmweber.org/BestPracticesST/) book.

## Workflow

1. **QC** per spot or cell with `scuttle` (library size, detected genes,
   mitochondrial fraction), keeping spots under tissue only. Plot QC metrics
   in space before filtering: low counts can be real tissue structure.
2. **Normalise** as in `single-cell.md` (`logNormCounts`).
3. **Spatially variable genes:** `nnSVG` (rank by likelihood-ratio statistic;
   adjust for covariates when needed).
4. **Spatial domains:** `BayesSpace` (`spatialCluster`) or clustering on a
   spatially aware embedding; check stability across the number of domains.
5. **Deconvolution of spot-based data** (Visium): `spacexr` RCTD with a
   matched single-cell reference (`census.md` or the study's own). Report
   the reference and its cell-type coverage; missing types bias every
   proportion.
6. **Condition comparisons:** pseudobulk per sample and domain or cell type,
   then edgeR or DESeq2 (`bulk-rnaseq.md`). Spots from one section are not
   independent replicates.

## Pitfalls

- Spatial autocorrelation makes spot-level p-values anti-conservative.
- Section, slide and capture area are batch factors.
- Deconvolution proportions are estimates; show their uncertainty or
  sensitivity to the reference.
