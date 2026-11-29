# Bulk RNA-seq: counts to differential expression

## Input

- Salmon or kallisto: import with `tximport` (`countsFromAbundance = "no"`)
  and `DESeqDataSetFromTximport()`; DESeq2 then uses the transcript-length
  offsets. For edgeR or limma, use `countsFromAbundance = "lengthScaledTPM"`
  instead. Never apply a second length correction.
- featureCounts or STAR gene counts: an integer matrix with genes in rows.
- Never pass TPM, FPKM or CPM to DESeq2 or edgeR.
- Align the sample table to the count columns by sample ID, not by row order;
  `stopifnot(identical(colnames(counts), samples$id))`.

## Design

- At least 3 biological replicates per group as a starting point; replicates
  are samples, not lanes. Collapse technical replicates (`collapseReplicates`).
- Batch in the design (`~ batch + condition`) only when batch is not
  confounded with condition; check with `table(samples$batch,
  samples$condition)`.
- Paired or repeated samples: subject in the design (DESeq2, edgeR), or
  `duplicateCorrelation` / `dream` (variancePartition) for limma.

## Workflow (DESeq2 by default)

```r
dds <- DESeqDataSetFromMatrix(counts, samples, design = ~ batch + condition)
keep <- edgeR::filterByExpr(counts(dds), group = samples$condition)
dds <- DESeq(dds[keep, ])
vsd <- vst(dds, blind = TRUE)      # QC only
plotPCA(vsd, intgroup = c("condition", "batch"))
res <- results(dds, name = "condition_treated_vs_control", alpha = 0.05)
res_shr <- lfcShrink(dds, coef = "condition_treated_vs_control", type = "apeglm")
```

- QC before trusting DE: PCA, sample distance heatmap, library sizes, outlier
  samples (Cook's distance). Report any sample removed, and why.
- Use `results()` statistics (Wald `stat`, `padj`) for testing and GSEA ranks;
  use shrunken LFC for ranking by effect size and plots.
- edgeR (`glmQLFit`, `glmQLFTest`) is the alternative for small samples or
  complex designs; limma-voom (`voomWithQualityWeights`) for large samples or
  many covariates.

## Report

Tested, filtered and significant gene counts; FDR level; design formula;
package versions. Pathways: `enrichment.md`.
