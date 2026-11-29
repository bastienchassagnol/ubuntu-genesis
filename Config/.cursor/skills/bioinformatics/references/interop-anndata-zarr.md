# R and Python objects: AnnData, H5AD and Zarr

AnnData is the exchange format between Bioconductor objects and Python
(scvi-tools, scVelo). H5AD is one file; Zarr is a directory store that
supports chunked and remote access.

## R side

| Direction | Tool |
| --- | --- |
| H5AD ↔ `SingleCellExperiment` without Python | `anndataR` (Bioconductor): `read_h5ad(path, as = "SingleCellExperiment")`, `write_h5ad()` |
| Zarr | `anndataR` reads and writes Zarr in recent releases; check the installed version's reference index before relying on it |
| H5AD through a managed Python | `zellkonverter::readH5AD()`, `writeH5AD()` (basilisk environment) |
| Seurat | `Seurat::as.SingleCellExperiment()` first, then the above |

## Python side

- `anndata` ≥ 0.12 with `zarr` ≥ 3; `ad.read_h5ad()`, `ad.read_zarr()`,
  `adata.write_zarr(path)`; `ad.concat()` (not the removed `concatenate`).
- Keep raw counts in `adata.layers["counts"]`; `adata.raw` is a snapshot, not
  necessarily counts.
- Align external metadata on `obs_names`, never on row order.

## Round-trip check (every conversion)

1. Same dimensions, `obs_names` and `var_names`, in the same order.
2. `counts` layer present, integer-valued, identical sums per cell.
3. `obs` columns and factor levels preserved; reductions (`obsm`) present
   when needed.
4. Record package versions on both sides.

Concatenation does not correct batch effects; integration is a separate step.
