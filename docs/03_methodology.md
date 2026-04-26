# Methodology - Global Energy Transition Dashboard

This is a **storytelling** project, not a predictive one. The methodology covers (1) how the synthetic panel is generated, (2) how aggregates are computed, (3) the scrollytelling design, and (4) how the production stack and the Dataiku-compatible notebook fallback line up.

---

## 1. Synthetic panel generator

For each country $c$, year $t \in \{1975, \ldots, 2024\}$, fuel $f \in \{\text{coal, oil, gas, nuclear, renewables}\}$:

$$
\text{consumption}_{c,t,f} = \text{base}_{c,f} \cdot g_c(t) \cdot \tau_{c,f}(t) \cdot (1 + \epsilon)
$$

where:
- $\text{base}_{c,f}$ is a country-fuel anchor drawn from a region-conditional log-normal.
- $g_c(t) = \exp(\rho_c (t - 1975))$ is per-country growth (~1-3%/yr).
- $\tau_{c,f}(t)$ is a logistic transition function: renewables share ramps up, coal ramps down on a country-specific schedule.
- $\epsilon \sim \mathcal{N}(0, 0.05)$ is multiplicative noise.

Then `share_pct` is normalized within each `(country, year)` group, and CO2 is computed as
$$ \text{co2\_mt}_{c,t,f} = \text{consumption}_{c,t,f} \cdot \kappa_f $$
with $\kappa_f$ being fuel-specific CO2 intensity (renewables and nuclear $\approx 0$).

## 2. Aggregations

Three core aggregates power the dashboard. All three can be computed by either DuckDB-WASM in the browser or the FastAPI `/aggregate` endpoint:

- **Timeseries** - per `(country, year)`, total `consumption_twh` and `co2_mt`.
- **Totals** - per `country`, sum across years and fuels.
- **Share evolution** - per `(country, year, fuel)`, `share_pct` over time.

```sql
-- DuckDB equivalent (runs in browser too)
SELECT country, year, SUM(consumption_twh) AS twh, SUM(co2_mt) AS mt
FROM panel
WHERE country IN ($countries) AND year BETWEEN $y0 AND $y1
GROUP BY 1, 2 ORDER BY 1, 2;
```

## 3. Scrollytelling design (7 steps)

1. **Hero** - global energy consumption since 1975 (stack chart with all 5 fuels).
2. **Coal peaks then plateaus** - highlight 2010-era coal peak.
3. **Gas as bridge fuel** - share rising in 2000s, plateauing late 2010s.
4. **Renewables exponential** - share % rising fast post-2015.
5. **Country picker activates** - reader picks a country; viz refits.
6. **Compare mode** - reader picks a second country; small-multiples align years.
7. **CO2 takeaway** - per-capita CO2 trend for the picked country vs world median.

Each step is a `<section>` whose intersection with the viewport drives the D3 transition state via the IntersectionObserver API.

## 4. Production stack vs. notebook fallback

| Layer | Production | Notebook fallback (Dataiku-compatible) |
|-------|-----------|-----------------------------------------|
| Data store | parquet shipped to client | `pd.read_parquet` from `../data/processed/` |
| Aggregations | DuckDB-WASM in browser | pandas groupby |
| Charts | D3 v7 + scroll observer | matplotlib + plotly (offline html) |
| Server | FastAPI `/aggregate` | n/a (notebook is self-contained) |

Both paths read the same parquet, so the notebook *is* the canonical truth and the production stack is an interactive presentation of it.

## 5. Evaluation
Storytelling KPIs (dwell time, drill-throughs) are tracked in `docs/04_evaluation.md`. There is no ML metric to optimize - quality is judged by narrative clarity, latency, and self-serve coverage of the panel.

## 6. References
- Tufte, *The Visual Display of Quantitative Information*.
- Bostock et al., *D3: Data-Driven Documents*.
- DuckDB-WASM docs - https://duckdb.org/docs/api/wasm/overview
- Pew Research scrollytelling guidelines.
