# Evaluation Plan - Global Energy Transition Dashboard

## 1. Narrative QA
Manually walk through all 7 scroll steps on desktop and mobile:
- Each step has a synced viz transition.
- Country picker resets state cleanly.
- Compare mode aligns years across small-multiples.
- Reduced-motion fallback disables transitions on `prefers-reduced-motion`.

## 2. Aggregate parity (browser vs server)
For 20 random `(country, year_range, fuel)` triples, compare:
- DuckDB-WASM result (browser)
- FastAPI `/aggregate` result (pandas / DuckDB CLI)
- Notebook pandas groupby result

All three must match within floating-point tolerance.

## 3. Latency benchmarks
| Path | Target |
|------|--------|
| DuckDB-WASM aggregate (50k rows) | < 80 ms (median, M1 laptop) |
| FastAPI `/aggregate` p95 | < 120 ms |
| First-meaningful-paint | < 2.5 s on 4G |

## 4. Coverage matrix
Confirm the synthetic panel covers:
- 200 countries
- 50 years (1975-2024)
- 5 fuels
- 50,000 rows total
- No missing `(country, year, fuel)` cell

## 5. Storytelling KPIs (post-launch)
| KPI | Target |
|-----|--------|
| Median dwell time | >= 3 min |
| Country drill-throughs / session | >= 4 |
| Compare-mode usage | >= 30% of sessions |
| Mobile bounce rate | < 50% |

## 6. Notebook reproducibility
- All 4 notebooks must run end-to-end on a stock Dataiku DSS kernel after `python -m energy_transition.data`.
- Outputs in the notebook should match the dashboard's headline numbers.

## 7. Deployment readiness checklist
- [ ] Synthetic panel parquet generated, committed under `data/processed/` (gitignored locally; CI re-generates)
- [ ] FastAPI `/health` and `/aggregate` return 200
- [ ] Next.js `npm run build` succeeds with `next export`
- [ ] DuckDB-WASM smoke test in browser passes
- [ ] Synthetic-data banner visible on every chart
