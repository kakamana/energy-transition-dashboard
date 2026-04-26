"""Feature engineering helpers for the energy-transition panel.

These are not ML features - they are derived series the dashboard and notebooks
both consume (per-capita proxies, decadal change, transition-stage labels).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def add_decade(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["decade"] = (out["year"] // 10) * 10
    return out


def add_growth_features(df: pd.DataFrame) -> pd.DataFrame:
    """Per-country YoY growth in total consumption and CO2."""
    out = df.copy()
    totals = (
        out.groupby(["country", "year"], as_index=False)
        .agg(total_twh=("consumption_twh", "sum"), total_co2_mt=("co2_mt", "sum"))
    )
    totals = totals.sort_values(["country", "year"])
    totals["yoy_twh_pct"] = (
        totals.groupby("country")["total_twh"].pct_change().fillna(0.0) * 100.0
    )
    totals["yoy_co2_pct"] = (
        totals.groupby("country")["total_co2_mt"].pct_change().fillna(0.0) * 100.0
    )
    return out.merge(totals, on=["country", "year"], how="left")


def transition_stage(df: pd.DataFrame) -> pd.DataFrame:
    """Label each (country, year) by transition stage based on renewables share."""
    out = df.copy()
    renew = (
        out[out["fuel"] == "renewables"][["country", "year", "share_pct"]]
        .rename(columns={"share_pct": "renewables_share"})
    )
    out = out.merge(renew, on=["country", "year"], how="left")
    bins = [-0.01, 5, 15, 30, 50, 101]
    labels = ["pre-transition", "early", "scaling", "mature", "leader"]
    out["stage"] = pd.cut(out["renewables_share"], bins=bins, labels=labels)
    return out


def build_feature_pipeline() -> Pipeline:
    """A trivial sklearn pipeline so the project's structure mirrors siblings."""
    numeric_cols = ["consumption_twh", "share_pct", "co2_mt"]
    pre = ColumnTransformer(
        transformers=[("num", StandardScaler(), numeric_cols)],
        remainder="drop",
    )
    return Pipeline(steps=[("pre", pre)])


def country_summary(df: pd.DataFrame) -> pd.DataFrame:
    out = (
        df.groupby("country", as_index=False)
        .agg(
            total_twh=("consumption_twh", "sum"),
            total_co2_mt=("co2_mt", "sum"),
            mean_renew_share=("share_pct", lambda s: float(np.mean(s.tail(50)))),
        )
    )
    return out
