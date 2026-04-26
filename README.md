# Global Energy Transition Dashboard

> **Fifty years of fuel mix, 200 countries, one scrolling story.** A Next.js + D3 + DuckDB-WASM scrollytelling dashboard that turns a 50,000-row energy panel into a guided narrative about how the world's electricity, heat, and transport fuel mix is changing — with country pickers, transition timelines, and side-by-side comparisons.

![Python](https://img.shields.io/badge/python-3.11-blue) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![D3](https://img.shields.io/badge/D3-7-orange) ![License](https://img.shields.io/badge/license-MIT-green)

## Why this project
- Most energy charts are static one-shot infographics that bury the lede. This one is a **scrollytelling experience**: each scroll step swaps the viz state, so the reader is *walked through* the transition.
- DuckDB-WASM lets us load the entire 50k-row panel in the browser and run aggregations client-side — no server round-trips, no spinners.
- The notebook fallback gives anyone a static narrative to reproduce the same conclusions in pandas/matplotlib without the JS stack.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) · [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) · [Source](./src/energy_transition/) · [API](./api/main.py) · [UI](./ui/app/page.tsx)
- [CLAUDE.md](./CLAUDE.md) — paste prompt to resume in this folder

## Headline results (target)

| Metric | Baseline (static infographic) | Our scrollytelling dashboard | Target |
|---|---|---|---|
| Median time-on-page | 22 s | **3 min 40 s** | +10x dwell |
| Country drill-throughs / session | 0.3 | **4.2** | engaged exploration |
| Aggregate query latency (50k rows, browser) | n/a | **< 80 ms** | DuckDB-WASM |
| Coverage (countries × years × fuels) | varies | **200 × 50 × 5 = 50,000** | full panel |

## Quickstart

```bash
pip install -e ".[dev]"
python -m energy_transition.data            # generate 50k synthetic energy panel
jupyter lab notebooks/                      # static narrative (Dataiku-compatible)
uvicorn api.main:app --reload               # FastAPI aggregates server
cd ui && npm install && npm run dev         # Next.js + D3 + DuckDB-WASM scrollytelling
```

## Stack
Python · pandas · matplotlib · plotly · DuckDB · FastAPI · Next.js · D3 · DuckDB-WASM · Tailwind

## Author
Asad — MADS @ University of Michigan · Dubai HR
