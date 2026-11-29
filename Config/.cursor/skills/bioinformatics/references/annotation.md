# Gene IDs and annotation

Replaces the upstream gget and BioServices guides with Bioconductor tools.

| Need | Tool |
| --- | --- |
| Offline symbol, Entrez, Ensembl mapping | `AnnotationDbi::mapIds(org.Hs.eg.db, keys, column, keytype, multiVals = "first")` |
| Pinned Ensembl release (gene coordinates, biotypes) | `AnnotationHub` → `EnsDb` (`ensembldb::genes()`) |
| Online queries (orthologues, attributes) | `biomaRt::useEnsembl(biomart = "genes", version = <release>)` |
| clusterProfiler mapping | `clusterProfiler::bitr()` |

Rules:

- Map on stable IDs (Ensembl gene IDs without version suffix) and keep the
  original column.
- Pin the release: Ensembl version or the `org.*.eg.db` Bioconductor version;
  write it in the codebook.
- Report unmapped and one-to-many IDs; never drop them silently.
- Cache biomaRt results to disk; the service is rate-limited and changes
  between releases.
