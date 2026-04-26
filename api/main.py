"""FastAPI for Global Energy Transition Dashboard.

Endpoints:
    GET /health
    GET /countries
    GET /aggregate?country=...&year_from=...&year_to=...&fuel=...

Returns pre-computed aggregates from the synthetic 50k-row panel.
"""
from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Energy Transition Dashboard - Aggregates", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AggregateResponse(BaseModel):
    timeseries: list[dict]
    totals: list[dict]
    share_evolution: list[dict]
    row_count: int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/countries")
def countries() -> dict:
    try:
        from energy_transition.serve import list_countries

        return {"countries": list_countries()}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@app.get("/aggregate", response_model=AggregateResponse)
def aggregate(
    country: Optional[list[str]] = Query(default=None),
    year_from: int = Query(default=1975, ge=1975, le=2024),
    year_to: int = Query(default=2024, ge=1975, le=2024),
    fuel: Optional[list[str]] = Query(default=None),
) -> AggregateResponse:
    if year_from > year_to:
        raise HTTPException(status_code=400, detail="year_from must be <= year_to")
    try:
        from energy_transition.serve import aggregate as agg_fn

        result = agg_fn(
            countries=country,
            year_range=(year_from, year_to),
            fuels=fuel,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    return AggregateResponse(**result)
