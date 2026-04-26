"""Smoke tests for the Energy Transition project."""
from __future__ import annotations

import pandas as pd
from fastapi.testclient import TestClient

from api.main import app
from energy_transition.data import make_panel, make_aggregates, FUELS, YEARS

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_panel_shape():
    df = make_panel(seed=70)
    # 200 countries x 50 years x 5 fuels = 50,000 rows
    assert len(df) == 200 * len(YEARS) * len(FUELS) == 50_000
    assert set(df.columns) == {
        "country",
        "year",
        "fuel",
        "consumption_twh",
        "share_pct",
        "co2_mt",
    }
    assert set(df["fuel"].unique()) == set(FUELS)


def test_panel_share_sums_to_100():
    df = make_panel(seed=70)
    sums = df.groupby(["country", "year"])["share_pct"].sum()
    assert ((sums - 100.0).abs() < 1e-6).all()


def test_aggregates_have_expected_columns():
    df = make_panel(seed=70)
    aggs = make_aggregates(df)
    assert set(aggs["timeseries"].columns) == {"country", "year", "consumption_twh", "co2_mt"}
    assert set(aggs["totals"].columns) == {"country", "total_twh", "total_co2_mt"}
    assert set(aggs["share_evolution"].columns) == {"country", "year", "fuel", "share_pct"}


def test_deterministic_seed():
    a = make_panel(seed=70)
    b = make_panel(seed=70)
    pd.testing.assert_frame_equal(a, b)
