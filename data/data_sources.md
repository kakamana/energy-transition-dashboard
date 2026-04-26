# Data Sources - Global Energy Transition Dashboard

## Primary
| # | Source | URL | Use |
|---|--------|-----|-----|
| 1 | Synthetic generator | `src/energy_transition/data.py` | The 50k-row energy panel |

## Reference / calibration anchors
| Source | URL | Use |
|--------|-----|-----|
| IEA World Energy Statistics | https://www.iea.org/data-and-statistics | Region-level consumption ranges |
| Our World in Data - Energy | https://ourworldindata.org/energy | Per-fuel CO2 intensity |
| BP Statistical Review of World Energy | https://www.bp.com/en/global/corporate/energy-economics.html | Historical fuel-mix shape |
| Ember - Global Electricity Review | https://ember-climate.org/ | Renewables share trajectory |

These references shaped the synthetic generator's plausibility ranges; no row in the published parquet is sourced from them.

## Real-data swap-in instructions
If you replace the synthetic panel with a real one (e.g. Our World in Data), keep the schema:
```
country, year, fuel, consumption_twh, share_pct, co2_mt
```
and drop the file at `data/processed/energy_panel.parquet`. The rest of the pipeline (aggregates, dashboard, notebooks) runs unchanged.
