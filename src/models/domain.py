"""Canonical domain DTOs for the recommendation pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

BudgetBand = Literal["low", "medium", "high"]


@dataclass(frozen=True)
class UserPreferences:
    location: str | None = None
    budget: BudgetBand | None = None
    cuisine: str | None = None
    min_rating: float | None = None
    additional_notes: str | None = None


@dataclass(frozen=True)
class Restaurant:
    id: str
    name: str
    location: str
    cuisine: list[str]
    cost: float | str | None
    budget_band: BudgetBand | None
    rating: float | None
    extra: dict[str, Any] | None = None


@dataclass(frozen=True)
class Recommendation:
    restaurant: Restaurant
    rank: int
    explanation: str


@dataclass(frozen=True)
class RecommendationMeta:
    filtered_count: int
    sent_to_llm: int
    used_fallback: bool


@dataclass(frozen=True)
class RecommendationResult:
    summary: str | None
    items: list[Recommendation] = field(default_factory=list)
    meta: RecommendationMeta = field(
        default_factory=lambda: RecommendationMeta(0, 0, True)
    )
