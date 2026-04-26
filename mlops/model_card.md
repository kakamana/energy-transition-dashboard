# Model Card - Global Energy Transition Dashboard

## Intended use
A scrollytelling dashboard explaining a synthetic 50,000-row energy panel.
**Not a predictive model**: the only "models" in the project are descriptive
trend fits and a country-clustering helper used to seed narrative groupings.

## Training data
Synthetic generator under `src/energy_transition/data.py`. 200 countries x 50 years x 5 fuels.
See `data/data_card.md`.

## Models / artifacts
- `country_clusters.joblib` - KMeans (k=5) clustering of countries by current
  fuel share + per-fuel slope. Used for narrative grouping only.

## Metrics (descriptive, no held-out test)
| Metric | Target |
|--------|--------|
| Aggregate latency (FastAPI p95) | < 120 ms |
| DuckDB-WASM aggregate (browser) | < 80 ms |
| First-meaningful-paint | < 2.5 s on 4G |
| Notebook reproducibility | All 4 notebooks run end-to-end on Dataiku DSS |

## Limitations
- Synthetic data: must be labeled as such. Numbers are plausible, not real.
- No causal claims about energy policy; the dashboard is a *descriptive* artifact.

## Ethical considerations
- Synthetic-data banner on every page.
- No PII; no real entities.

## Ownership
- On-call: Asad
- Runbook: `mlops/runbook.md` (TBD)
