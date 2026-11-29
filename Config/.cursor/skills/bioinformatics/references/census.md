# CELLxGENE Census reference data

The R package `cellxgene.census` is distributed from R-universe, not CRAN:

```r
install.packages("cellxgene.census",
  repos = c("https://chanzuckerberg.r-universe.dev", "https://cloud.r-project.org"))
```

Use it to pull reference cells for annotation (`SingleR`) or a scANVI
reference atlas (`scvi-tools.md`).

```r
census <- cellxgene.census::open_soma(census_version = "<pinned release>")
sce <- cellxgene.census::get_single_cell_experiment(
  census, organism = "Homo sapiens",
  obs_value_filter = "tissue_general == 'lung' & is_primary_data == TRUE",
  obs_column_names = c("cell_type", "donor_id", "assay", "dataset_id"))
census$close()
```

Rules:

- Pin `census_version` (a dated long-term release) and record it.
- Filter `is_primary_data == TRUE` to avoid duplicated cells across datasets.
- Keep `dataset_id` and `donor_id`: they are batch and replicate units.
- Queries can return millions of cells; filter by tissue, assay and disease
  first, and count with `obs` only before fetching `X`.
- Python equivalent: `cellxgene_census` (same filters), for scvi-tools
  pipelines.
