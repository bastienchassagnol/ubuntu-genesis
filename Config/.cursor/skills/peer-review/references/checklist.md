# Peer-review checklist and claim–evidence matrix

## Claim–evidence matrix

| # | Claim (quoted, with location) | Evidence offered | Adequate? | Comment |
| --- | --- | --- | --- | --- |
| 1 | "…" (Abstract, l. 4) | Fig. 2B, Table 3 | partly | effect shown in one cohort only |

Adequate: yes, partly, no, or cannot assess (say what is missing).

## Design and analysis

- Question and estimand stated; the analysis targets that estimand.
- Unit of replication: patients, animals, donors, samples or cells; tests use
  the right unit (no pseudoreplication).
- Sample size justified (power or precision); attrition and exclusions
  reported with reasons.
- Randomisation, blinding, allocation concealment where applicable.
- Confounding and batch: measured, adjusted, or designed out.
- Model matches the outcome type and dependence (clustering, repeated
  measures); assumptions checked.
- Multiplicity strategy pre-specified (FDR or hierarchical,
  `statistical-modelling` rule).
- Estimates with intervals, not p-values alone; effect sizes interpretable.
- Baselines and comparators current and fairly tuned.
- Leakage: feature selection or tuning outside the test folds.
- Reproducibility: data and code availability, software versions, seeds.

## Reporting

- The reporting guideline that matches the design (CONSORT, STROBE, PRISMA,
  ARRIVE, TRIPOD, MIQE, ...) is followed; check the current version on the
  EQUATOR Network.
- Figures: each answers one question; axes, units, n and error bars defined.
- Claims in the abstract and discussion do not exceed the results.
- Limitations stated, including those the reviewer sees.

## Comment template

```text
[Major|Minor] <location>
Problem: <what is wrong or missing>
Why it matters: <effect on the conclusions>
Request: <analysis, data, or wording that would resolve it>
```
