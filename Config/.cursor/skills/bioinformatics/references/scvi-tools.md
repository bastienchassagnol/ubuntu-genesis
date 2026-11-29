# scvi-tools (Python): integration and label transfer

Use when a probabilistic deep-learning model is the method: multi-batch or
multi-omics integration, atlas mapping. Environment with `uv`, pinned
versions (`scvi-tools`, `scanpy`, `anndata`, `torch`); GPU optional.
Objects come from R through `interop-anndata-zarr.md`.

## Model by input

| Data | Model |
| --- | --- |
| RNA counts, batches | `SCVI` |
| RNA counts + partial labels, atlas mapping | `SCANVI` |
| CITE-seq (RNA + protein) | `TOTALVI` |
| RNA + ATAC (MuData) | `MULTIVI` |
| ATAC only | `PEAKVI` |

## scVI → scANVI for semi-supervised annotation (default for label transfer)

```python
scvi.model.SCVI.setup_anndata(ref, layer="counts", batch_key="dataset_id")
vae = scvi.model.SCVI(ref, n_latent=20, gene_likelihood="nb")
vae.train(max_epochs=400, early_stopping=True)
lvae = scvi.model.SCANVI.from_scvi_model(
    vae, labels_key="cell_type", unlabeled_category="Unknown")
lvae.train(max_epochs=20)
lvae.save("ref_scanvi/", save_anndata=False)

# query: same genes, same order, raw counts; labels set to "Unknown"
scvi.model.SCANVI.prepare_query_anndata(query, "ref_scanvi/")
q = scvi.model.SCANVI.load_query_data(query, "ref_scanvi/")
q.train(max_epochs=100, plan_kwargs={"weight_decay": 0.0})
query.obs["pred"] = q.predict()
query.obs["pred_prob"] = q.predict(soft=True).max(axis=1)
```

- Reference: labelled atlas (Census, `census.md`) or an annotated in-house
  dataset. The reference fixes the gene set; query genes must match it.
- Report the prediction probability; low-confidence cells stay unassigned.
- Validate transferred labels with known markers in the query.

## Checks and pitfalls

- Input: raw non-negative integer counts in a layer; never reverse-transform
  log values. `setup_anndata` registers data, it does not normalise.
- HVGs: `scanpy.pp.highly_variable_genes(flavor="seurat_v3", layer="counts",
  batch_key=...)`.
- Do not add donor or condition as covariates by default: they can remove the
  biology under study.
- A well-mixed UMAP does not validate integration; check label conservation
  and batch mixing metrics (e.g. scib-metrics).
- Posterior DE scores are not p-values, and cell-level DE is not replicate-
  level DE: condition tests use pseudobulk in R (`single-cell.md`).
- Save the model with its version; reload only with the same version.
