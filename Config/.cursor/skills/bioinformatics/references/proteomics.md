# Proteomics from intensities

Input: the search engine's output (MaxQuant `proteinGroups.txt` or
`evidence.txt`, DIA-NN report), not raw spectra. Record engine, version, FASTA
release and FDR settings.

## Workflow

1. **Import** into `QFeatures` (`readQFeatures()`), keeping PSM or precursor,
   peptide and protein levels linked. Remove contaminants, reverse hits and
   proteins identified only by site.
2. **Missing values:** `zeroIsNA()`, then inspect the pattern
   (`nNA()`; missingness against intensity). Low-intensity dependence means
   missing not at random (MNAR, left-censored): impute with a down-shifted or
   `MinProb`-type method; random missingness (MAR): kNN or `msImpute`. State
   the choice and run a sensitivity analysis with an alternative.
3. **Transform and normalise:** `logTransform(base = 2)`, then
   `normalize(method = "center.median")` or quantile; check with density and
   boxplots per sample.
4. **Aggregate** peptides to proteins (`aggregateFeatures()`, robust summary).
5. **Differential abundance:** `limma` (`lmFit`, `eBayes(trend = TRUE)`) on
   protein log-intensities, or `MSstats` for its feature-level linear mixed
   model. Paired or blocked designs as in `bulk-rnaseq.md`.
6. **Report** proteins quantified, imputed values per sample, FDR level.

## Pitfalls

- Imputation creates certainty that is not there; flag hits driven by imputed
  values.
- Normalisation assumes most proteins do not change; check this for
  enrichment or pull-down experiments.
- TMT batches (plexes) need a reference channel or a batch term.
