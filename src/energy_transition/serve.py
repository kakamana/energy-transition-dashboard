"""Aggregate-server helpers used by api/main.py.

Pre-loads parquet on first call and answers /aggregate queries with pandas.
DuckDB is also available for the same query if you prefer SQL.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROCESSED = DATA_DIR / "processed"
PANEL_PATH = PROCESSED / "energy_panel.parquet"


@lru_cache(maxsize=1)
def load_panel() -> pd.DataFrame:
    if not PANEL_PATH.exists():
        raise FileNotFoundError(
            f"{PANEL_PATH} not found - run `python -m energy_transition.data` first."
        )
    return pd.read_parquet(PANEL_PATH)


def aggregate(
    countries: list[str] | None = None,
    year_range: tuple[int, int] | None = None,
    fuels: list[str] | None = None,
) -> dict:
    df = load_panel()
    if countries:
        df = df[df["country"].isin(countries)]
    if year_range is not None:
        y0, y1 = year_range
        df = df[(df["year"] >= y0) & (df["year"] <= y1)]
    if fuels:
        df = df[df["fuel"].isin(fuels)]

    timeseries = (
        df.groupby(["country", "year"], as_index=False)
        .agg(consumption_twh=("consumption_twh", "sum"), co2_mt=("co2_mt", "sum"))
        .to_dict(orient="records")
    )
    totals = (
        df.groupby("country", as_index=False)
        .agg(total_twh=("consumption_twh", "sum"), total_co2_mt=("co2_mt", "sum"))
        .to_dict(orient="records")
    )
    share_evolution = (
        df[["country", "year", "fuel", "share_pct"]].to_dict(orient="records")
    )
    return {
        "timeseries": timeseries,
        "totals": totals,
        "share_evolution": share_evolution,
        "row_count": int(len(df)),
    }


def list_countries() -> list[str]:
    df = load_panel()
    return sorted(df["country"].unique().tolist())
