# Data Card - Global Energy Transition Dashboard

## Dataset composition

| Layer | Source | Rows x cols | Purpose |
|-------|--------|-------------|---------|
| Panel | Synthetic generator (`src/energy_transition/data.py`) | 50,000 x 6 | Country x year x fuel energy + CO2 panel |

## Synthetic-data disclaimer
**This dataset is synthetic.** It is calibrated to plausible IEA-style ranges per region but does not represent any single real country. Every chart in the production UI carries a "synthetic data" banner.

## Schema
| Column | Type | Description |
|--------|------|-------------|
| `country` | str | One of 200 country names (5 regions x 40) |
| `year` | int | 1975..2024 inclusive |
| `fuel` | str | One of `coal, oil, gas, nuclear, renewables` |
| `consumption_twh` | float | Annual final consumption in TWh |
| `share_pct` | float | % of that country-year's total energy mix |
| `co2_mt` | float | CO2 emissions in megatonnes |

## Generation parameters
- Seed: 70
- Region anchors: 5 regions (Africa, Americas, Asia, Europe, Oceania), 40 countries each
- CO2 intensity: coal=0.95, oil=0.74, gas=0.50, nuclear=0.00, renewables=0.02 (Mt CO2 / TWh)
- Logistic transition shapes per country control coal phase-out and renewables ramp.

## Splits
N/A - this is a storytelling dataset, not an ML training set.

## PII
None. No real entities; no individuals.

## Reproducing
```bash
python -m energy_transition.data
```
Writes `data/processed/energy_panel.parquet` (~1 MB compressed).

## Licensing
MIT (this repo). Synthetic data is freely re-distributable.
