# Single-cell RNA-seq: Bioconductor OSCA

Default ecosystem: [Orchestrating Single-Cell Analysis](https://bioconductor.org/books/release/OSCA/)
(SingleCellExperiment). Seurat objects from collaborators: convert with
`Seurat::as.SingleCellExperiment()`; H5AD: `interop-anndata-zarr.md`.

## Workflow

1. **Load** counts into `SingleCellExperiment` with `assay(sce, "counts")`
   holding raw integers. Keep sample, donor and batch in `colData`.
2. **QC** per sample: `scuttle::perCellQCMetrics()` with mitochondrial genes as
   a subset, then `perCellQCFilters()` or `isOutlier(..., nmads = 3,
   batch = sample)`. Adaptive MAD thresholds, not fixed cut-offs copied from
   another dataset. Doublets: `scDblFinder` per sample.
3. **Normalise:** `scran::quickCluster()` + `computeSumFactors()`, then
   `scuttle::logNormCounts()`.
4. **Features:** `scran::modelGeneVar()` (block on sample), `getTopHVGs()`.
5. **Reduce:** `scater::runPCA()`; integration across batches with
   `batchelor::fastMNN()` or scVI (`scvi-tools.md`); `runUMAP()` for display
   only.
6. **Cluster:** `scran::clusterCells()` with a `bluster` graph parameter;
   check stability across resolutions (`statistical-modelling` rule,
   clustering), not one UMAP.
7. **Annotate:** `SingleR` with a `celldex` or Census reference
   (`census.md`); keep the pruned labels and delta scores. Atlas label
   transfer with uncertainty: scANVI (`scvi-tools.md`).
8. **Differential expression between conditions:** pseudobulk per sample and
   cell type (`scuttle::aggregateAcrossCells()` or `muscat::aggregateData()`),
   then edgeR or DESeq2 with samples as replicates (`bulk-rnaseq.md`).
   Marker genes for clusters (`scran::findMarkers()`) are descriptive, not
   condition tests.

## Pitfalls

- Cells are not replicates; cell-level tests inflate significance.
- Do not regress out biology of interest (cell cycle, condition) by default.
- UMAP distances and cluster sizes are not quantitative evidence.
- Keep raw counts in the object through every step.
