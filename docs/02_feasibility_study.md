# Feasibility Study - Global Energy Transition Dashboard

## 1. Data feasibility

### Synthetic energy panel
- **Generator:** `src/energy_transition/data.py::make_panel`
- **Shape:** 200 countries x 50 years (1975-2024) x 5 fuels = 50,000 rows.
- **Schema:** `country, year, fuel, consumption_twh, share_pct, co2_mt`.
- **Calibration anchors:** plausible IEA-style ranges by region (per-capita TWh and CO2 intensity per fuel).
- **Why synthetic:** the project's value is the *interactive narrative* - the underlying data only needs to be plausible. A reproducible generator beats licensed real data for a public portfolio.

### Real-data swap-in (later)
- IEA World Energy Statistics
- Our World in Data energy dataset (CC-BY)
- BP Statistical Review of World Energy
- Drop the same `country, year, fuel, consumption_twh, share_pct, co2_mt` columns into `data/processed/` and the rest of the pipeline runs unchanged.

## 2. Technical feasibility
- **Stack:** Next.js 14 + D3 v7 + DuckDB-WASM + Tailwind. FastAPI for server-side aggregates fallback.
- **Browser bundle:** DuckDB-WASM is ~6 MB gzipped; the panel parquet is ~1 MB compressed. Acceptable on broadband + cached.
- **Notebook fallback:** pandas + matplotlib + plotly only. No JS. Fits a Dataiku DSS kernel.

## 3. Economic feasibility
| Line item | Monthly cost |
|-----------|--------------|
| Static UI on Vercel free tier | $0 |
| 1 small container for FastAPI | ~$8 |
| Storage | $0 |
| **Total** | **~$8 / mo** |

## 4. Operational feasibility
- Static export works fully without the FastAPI - the API is a fallback for browsers that block WASM.
- Notebook is the canonical reproducible artifact; it can be re-run on any laptop.

## 5. Ethical / legal feasibility
- Synthetic data: **must be labeled as such** on every chart and in the data card.
- Open license (MIT) - free to remix.
- Narrative bias: counter via global "show all countries" view + transparent generator code.

## 6. Recommendation
**Go.** The narrative format is the differentiator; synthetic data unblocks the portfolio without licensing friction; the notebook fallback satisfies Dataiku DSS compatibility.
