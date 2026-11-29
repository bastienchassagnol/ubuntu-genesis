# Pathway enrichment with clusterProfiler

## Choose the method

| Input | Method | Function |
| --- | --- | --- |
| Thresholded hit list (e.g. padj < 0.05) | Over-representation (ORA) | `enrichGO()`, `enrichKEGG()`, `enricher()` with `msigdbr` sets |
| Full ranked list | GSEA | `gseGO()`, `GSEA()`; `fgsea::fgsea()` for speed |

Never threshold before GSEA; never run ORA without a background.

## ORA

- `universe` = genes that were tested (passed filtering), mapped with the same
  ID type as the hits; never the whole genome.
- `minGSSize = 15`, `maxGSSize = 500` as a starting point; report the values.

## GSEA

- Rank by the DESeq2 Wald `stat` (or limma `t`, edgeR signed
  `-log10(p)`): one value per gene, ties broken, duplicates collapsed.
- `seed = TRUE` and a fixed `set.seed()`; `eps = 0` for exact small p-values
  in fgsea.

## Gene sets and IDs

- `msigdbr(species = "Homo sapiens", collection = "H")` (argument names
  changed across msigdbr versions; check the installed one). Record the
  MSigDB release.
- ID mapping: `bitr()` or `annotation.md`; report genes lost in mapping.
  Organism or ID mismatch silently gives no hits.

## Multiplicity and redundancy

- clusterProfiler adjusts with BH by default (`pAdjustMethod`); fgsea
  returns `padj` (BH). Classic GSEA FDR q-values are not the same quantity;
  name the method used.
- GO redundancy: `simplify()` on enrichGO results, or `enrichplot::pairwise_termsim()`
  + `emapplot()` to show term clusters.

## Interpretation

Enrichment means over-representation or rank shift, not pathway activation.
Plots: `data-visualisation` skill, `references/enrichment-plots.md`.
