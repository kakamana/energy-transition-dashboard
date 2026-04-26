"""Synthetic energy panel generator.

Builds a 200 (countries) x 50 (years) x 5 (fuels) = 50,000 row panel:
    country, year, fuel, consumption_twh, share_pct, co2_mt

Run as a module:
    python -m energy_transition.data

Writes:
    data/processed/energy_panel.parquet
    data/processed/energy_panel.csv      (small, browser-friendly)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
RAW = DATA_DIR / "raw"
PROCESSED = DATA_DIR / "processed"

YEARS = list(range(1975, 2025))  # 50 years
FUELS = ["coal", "oil", "gas", "nuclear", "renewables"]
REGIONS = ["Africa", "Americas", "Asia", "Europe", "Oceania"]
COUNTRIES_PER_REGION = 40  # 5 * 40 = 200 countries

# Fuel CO2 intensity (Mt CO2 per TWh consumed) - rough public-domain anchors.
CO2_INTENSITY = {
    "coal": 0.95,
    "oil": 0.74,
    "gas": 0.50,
    "nuclear": 0.0,
    "renewables": 0.02,
}

# Region-level base consumption multipliers.
REGION_SCALE = {
    "Africa": 0.5,
    "Americas": 1.4,
    "Asia": 1.6,
    "Europe": 1.2,
    "Oceania": 0.7,
}


def _country_names(seed: int = 70) -> pd.DataFrame:
    """Generate 200 plausible country names tagged by region."""
    rng = np.random.default_rng(seed)
    rows = []
    for region in REGIONS:
        for i in range(COUNTRIES_PER_REGION):
            rows.append({"country": f"{region}-Country-{i + 1:02d}", "region": region})
    return pd.DataFrame(rows)


def _logistic(t: np.ndarray, midpoint: float, k: float) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-k * (t - midpoint)))


def make_panel(seed: int = 70) -> pd.DataFrame:
    """Build the full synthetic energy panel."""
    rng = np.random.default_rng(seed)
    countries = _country_names(seed)
    years = np.array(YEARS, dtype=float)

    rows = []
    for _, crow in countries.iterrows():
        country, region = crow["country"], crow["region"]
        # Per-country growth rate (1-3% / yr)
        rho = rng.uniform(0.005, 0.030)
        growth = np.exp(rho * (years - 1975.0))

        # Per-country transition timing: when does coal phase out / renewables ramp?
        coal_mid = rng.uniform(2005, 2025)
        renew_mid = rng.uniform(2010, 2030)
        gas_mid = rng.uniform(1990, 2015)

        coal_share_curve = 0.5 - 0.4 * _logistic(years, coal_mid, 0.20)
        renew_share_curve = 0.05 + 0.45 * _logistic(years, renew_mid, 0.18)
        gas_share_curve = 0.05 + 0.20 * _logistic(years, gas_mid, 0.12)
        oil_share_curve = np.full_like(years, 0.20) - 0.05 * _logistic(years, 2010, 0.10)
        nuclear_share_curve = np.full_like(years, 0.10) + rng.normal(0, 0.01, size=years.shape)

        # Stack and renormalize so shares sum to 1 in every year.
        stack = np.vstack(
            [
                np.maximum(coal_share_curve, 0.01),
                np.maximum(oil_share_curve, 0.05),
                np.maximum(gas_share_curve, 0.02),
                np.maximum(nuclear_share_curve, 0.0),
                np.maximum(renew_share_curve, 0.02),
            ]
        )
        stack = stack / stack.sum(axis=0, keepdims=True)

        # Per-country base consumption (TWh in 1975), region-scaled.
        base_total = rng.lognormal(mean=2.0, sigma=0.7) * REGION_SCALE[region]
        total_twh = base_total * growth

        for i, fuel in enumerate(FUELS):
            shares = stack[i]
            noise = rng.normal(1.0, 0.05, size=years.shape)
            consumption = total_twh * shares * noise
            consumption = np.clip(consumption, 0.001, None)
            co2 = consumption * CO2_INTENSITY[fuel]
            for j, year in enumerate(years.astype(int)):
                rows.append(
                    {
                        "country": country,
                        "year": int(year),
                        "fuel": fuel,
                        "consumption_twh": float(consumption[j]),
                        "share_pct": float(shares[j] * 100.0),
                        "co2_mt": float(co2[j]),
                    }
                )

    df = pd.DataFrame(rows)
    # Renormalize share_pct exactly inside (country, year) groups.
    totals = df.groupby(["country", "year"])["consumption_twh"].transform("sum")
    df["share_pct"] = (df["consumption_twh"] / totals) * 100.0
    return df


def write_panel(df: pd.DataFrame) -> dict[str, Path]:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    parquet_path = PROCESSED / "energy_panel.parquet"
    csv_path = PROCESSED / "energy_panel.csv"
    df.to_parquet(parquet_path, index=False)
    df.to_csv(csv_path, index=False)
    return {"parquet": parquet_path, "csv": csv_path}


def make_aggregates(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Pre-compute the three aggregates used by the dashboard."""
    timeseries = (
        df.groupby(["country", "year"], as_index=False)
        .agg(consumption_twh=("consumption_twh", "sum"), co2_mt=("co2_mt", "sum"))
    )
    totals = (
        df.groupby("country", as_index=False)
        .agg(total_twh=("consumption_twh", "sum"), total_co2_mt=("co2_mt", "sum"))
    )
    share_evolution = df[["country", "year", "fuel", "share_pct"]].copy()
    return {"timeseries": timeseries, "totals": totals, "share_evolution": share_evolution}


def write_aggregates(aggs: dict[str, pd.DataFrame]) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for name, frame in aggs.items():
        frame.to_parquet(PROCESSED / f"agg_{name}.parquet", index=False)


if __name__ == "__main__":
    df = make_panel()
    paths = write_panel(df)
    aggs = make_aggregates(df)
    write_aggregates(aggs)
    print(f"wrote {len(df):,} rows -> {paths['parquet']}")
    print(f"           {paths['csv']}")
    for name, frame in aggs.items():
        print(f"  agg {name:18s} {len(frame):>7,} rows")
