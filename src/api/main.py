"""FastAPI layer exposing the recommendation service to the Next.js frontend.

Run from the project root:

    uvicorn src.api.main:app --reload --port 8000
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from dataclasses import replace
from typing import Any, AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.config import Config, settings
from src.data.loader import load_restaurants
from src.models.domain import Recommendation, RecommendationResult, Restaurant
from src.services.prompt import MAX_NOTES_CHARS
from src.services.recommend import recommend
from src.ui.catalog import cuisine_options, location_options
from src.ui.preferences import PreferenceFormData, parse_preferences

logger = logging.getLogger(__name__)

BUDGETS = ["low", "medium", "high"]


class PreferencesIn(BaseModel):
    location: str | None = None
    budget: str | None = None
    cuisine: str | None = None
    min_rating: float | None = Field(default=None, ge=0, le=5)
    top_n: int | None = Field(default=None, ge=1, le=20)
    additional_notes: str | None = Field(default=None, max_length=MAX_NOTES_CHARS)


class AppState:
    restaurants: list[Restaurant] = []
    locations: list[str] = []
    cuisines: list[str] = []
    config: Config = settings


state = AppState()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Load the catalog once at startup so requests stay fast."""
    try:
        state.restaurants = load_restaurants(settings)
        state.locations = [o for o in location_options(state.restaurants) if o != "Any"]
        state.cuisines = [o for o in cuisine_options(state.restaurants) if o != "Any"]
        logger.info("Catalog ready: %s restaurants", len(state.restaurants))
    except Exception:  # noqa: BLE001 — keep the API up; endpoints report the error
        logger.exception("Failed to load restaurant catalog")
    yield


app = FastAPI(title="BiteMind API", version="1.0.0", lifespan=lifespan)


def _restaurant_json(r: Restaurant) -> dict[str, Any]:
    return {
        "id": r.id,
        "name": r.name,
        "location": r.location,
        "cuisine": list(r.cuisine),
        "cost": r.cost,
        "budget_band": r.budget_band,
        "rating": r.rating,
    }


def _recommendation_json(item: Recommendation) -> dict[str, Any]:
    return {
        "rank": item.rank,
        "explanation": item.explanation,
        "restaurant": _restaurant_json(item.restaurant),
    }


def _result_json(result: RecommendationResult) -> dict[str, Any]:
    return {
        "summary": result.summary,
        "items": [_recommendation_json(i) for i in result.items],
        "meta": {
            "filtered_count": result.meta.filtered_count,
            "sent_to_llm": result.meta.sent_to_llm,
            "used_fallback": result.meta.used_fallback,
        },
    }


def _require_catalog() -> list[Restaurant]:
    if not state.restaurants:
        raise HTTPException(
            status_code=503,
            detail="Restaurant data could not be loaded. Check your network or cache, then try again.",
        )
    return state.restaurants


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/status")
def status() -> dict[str, Any]:
    cfg = state.config
    return {
        "llm_configured": cfg.llm_configured,
        "model": cfg.llm_model if cfg.llm_configured else None,
        "top_n_results": cfg.top_n_results,
        "top_k_candidates": cfg.top_k_candidates,
        "catalog_size": len(state.restaurants),
    }


@app.get("/api/options")
def options() -> dict[str, Any]:
    _require_catalog()
    return {
        "locations": state.locations,
        "cuisines": state.cuisines,
        "budgets": BUDGETS,
        "defaults": {
            "min_rating": 4.0,
            "top_n": max(1, min(state.config.top_n_results or 5, 20)),
        },
    }


@app.post("/api/recommendations")
def create_recommendations(body: PreferencesIn) -> JSONResponse:
    restaurants = _require_catalog()

    parsed = parse_preferences(
        PreferenceFormData(
            location=body.location or "Any",
            budget=body.budget or "Any",
            cuisine=body.cuisine or "Any",
            min_rating=body.min_rating,
            top_n=body.top_n,
            additional_notes=body.additional_notes or "",
        )
    )
    if not parsed.ok or parsed.preferences is None:
        return JSONResponse(status_code=422, content={"errors": parsed.errors})

    run_config = state.config
    if parsed.top_n is not None:
        run_config = replace(state.config, top_n_results=parsed.top_n)

    try:
        result = recommend(
            parsed.preferences,
            restaurants=restaurants,
            config=run_config,
        )
    except Exception:  # noqa: BLE001 — don't leak internals to the client
        logger.exception("Recommendation failed")
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while fetching recommendations. Please try again.",
        ) from None

    return JSONResponse(content=_result_json(result))
