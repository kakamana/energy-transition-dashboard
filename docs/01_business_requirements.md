# Business Requirements - Global Energy Transition Dashboard

## 1. Problem Statement
Energy-transition reporting is dominated by static infographics: a single chart of "% renewables by country in 2024" that the reader scrolls past in 20 seconds. Policy analysts, journalists, and educated lay readers need an *interactive* explanation of how the world got here - 50 years of fuel-mix change across 200 countries - that lets them ask their own questions ("how does Germany compare to Poland on coal phase-out?") without leaving the page.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| Climate / energy journalist | Compelling embeddable narrative | Avg dwell time > 3 minutes |
| Policy analyst | Per-country drill-down | Country-picker + comparison mode |
| Educator | Reproducible classroom material | Notebook fallback + open data |
| Engaged reader | "What about my country?" | Scroll-driven self-serve exploration |

## 3. Business Objectives
1. Convert a 50,000-row energy panel into a guided **7-step scrollytelling narrative**.
2. Allow client-side aggregation via **DuckDB-WASM** with sub-100 ms latency.
3. Provide a **country-comparison mode** for any 2 countries.
4. Ship a **notebook fallback** that reproduces the same conclusions in pandas + matplotlib (Dataiku-compatible).

## 4. KPIs
| KPI | Definition | Target | Baseline |
|-----|-----------|--------|----------|
| Median dwell time | Time on dashboard page | >= 3 min | 22 s (static infographic) |
| Country drill-throughs | Picker interactions per session | >= 4 | 0.3 |
| DuckDB-WASM aggregate latency | Query 50k rows in browser | < 80 ms | n/a |
| Aggregate-endpoint latency | FastAPI `/aggregate` p95 | < 120 ms | n/a |

## 5. Scope
**In scope:** synthetic 200 x 50 x 5 panel; 5 fuels (coal, oil, gas, nuclear, renewables); per-country and global views.
**Out of scope:** real-time grid data, hour-level demand, sub-national geographies.

## 6. Constraints & Assumptions
- **Browser-friendly:** dataset under 5 MB compressed parquet for DuckDB-WASM.
- **Static-host friendly:** Next.js export should work on any CDN.
- **Notebook fallback:** must run on a stock Dataiku DSS Python kernel (no GPU, no Node).
- **Reproducibility:** synthetic generator seeded; calibrated to plausible IEA-style ranges.

## 7. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Synthetic numbers misread as real | Medium | High | Header banner + data-card disclaimer on every page |
| Browser memory blowout on slow devices | Low | Medium | DuckDB-WASM pre-aggregates; lazy load |
| Scroll-jank on mobile | Medium | Medium | Throttle scroll handlers; prefers-reduced-motion fallback |
| Story bias (cherry-picked countries) | Medium | High | Country-picker + "show all" view to counter narrative bias |

## 8. Timeline
- **Week 1** - Synthetic data generator + EDA notebook
- **Week 2** - FastAPI aggregates + parquet export for browser
- **Week 3** - Next.js + D3 scrollytelling skeleton with 7 narrative steps
- **Week 4** - Country picker + comparison mode + DuckDB-WASM wiring
- **Week 5** - Polish, narrative copy, ship
