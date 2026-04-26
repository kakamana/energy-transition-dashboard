"""Lightweight 'models' for a storytelling project.

Energy Transition is a viz project, not a predictive one - but the structure
mirrors its sibling projects, so we still expose:
    - a trend fitter (linear + LOESS-style smoothing)
    - a clustering helper to group countries by transition trajectory
    - save/load helpers via joblib
"""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def fit_country_trend(df: pd.DataFrame, country: str, fuel: str) -> dict:
    """Fit a linear trend on share_pct over years for one country/fuel."""
    sub = df[(df["country"] == country) & (df["fuel"] == fuel)].sort_values("year")
    X = sub[["year"]].values
    y = sub["share_pct"].values
    model = LinearRegression().fit(X, y)
    return {
        "country": country,
        "fuel": fuel,
        "slope_pct_per_year": float(model.coef_[0]),
        "intercept": float(model.intercept_),
        "r2": float(model.score(X, y)),
    }


def cluster_countries(df: pd.DataFrame, k: int = 5, seed: int = 70) -> pd.DataFrame:
    """Cluster countries by their fuel-share evolution (last-year shares + slope)."""
    last_year = df["year"].max()
    last = (
        df[df["year"] == last_year]
        .pivot_table(index="country", columns="fuel", values="share_pct", aggfunc="mean")
        .fillna(0.0)
    )
    slopes = []
    for country in last.index:
        for fuel in df["fuel"].unique():
            t = fit_country_trend(df, country, fuel)
            slopes.append({"country": country, "fuel": fuel, "slope": t["slope_pct_per_year"]})
    slopes_df = (
        pd.DataFrame(slopes)
        .pivot_table(index="country", columns="fuel", values="slope", aggfunc="mean")
        .add_suffix("_slope")
    )
    feats = last.join(slopes_df).fillna(0.0)
    scaler = StandardScaler()
    X = scaler.fit_transform(feats.values)
    km = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X)
    feats = feats.copy()
    feats["cluster"] = km.labels_
    return feats.reset_index()


def save(obj, name: str) -> Path:
    path = MODEL_DIR / name
    joblib.dump(obj, path)
    return path


def load(name: str):
    return joblib.load(MODEL_DIR / name)


def train_all(df: pd.DataFrame) -> dict[str, Path]:
    """Convenience: fit everything and save."""
    clusters = cluster_countries(df)
    out_paths = {"clusters": save(clusters, "country_clusters.joblib")}
    return out_paths
