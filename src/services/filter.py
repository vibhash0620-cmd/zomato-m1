"""Structured candidate filter: deterministic prefs → restaurant shortlist."""

from __future__ import annotations

from src.config import Config, settings
from src.data.schema import normalize_cuisine
from src.models.domain import BudgetBand, Restaurant, UserPreferences

_VALID_BUDGETS: set[str] = {"low", "medium", "high"}


def filter_candidates(
    restaurants: list[Restaurant],
    preferences: UserPreferences,
    *,
    top_k: int | None = None,
    config: Config | None = None,
) -> list[Restaurant]:
    """Apply structured filters, then optionally truncate to top-K by rating.

    Rules (architecture / Phase 2):
    - location, budget, cuisine, min_rating are hard filters when set
    - blank / whitespace-only prefs are treated as unset (P07, P08)
    - ``additional_notes`` are never used as hard filters (F08)
    - missing preference field → no constraint on that dimension (P01–P03)
    - empty match → empty list; no constraint relaxation in this phase (F01)
    """
    cfg = config or settings
    limit = cfg.top_k_candidates if top_k is None else top_k

    matched = [r for r in restaurants if _matches(r, preferences)]
    return select_top_k(matched, limit)


def apply_filters(
    restaurants: list[Restaurant],
    preferences: UserPreferences,
) -> list[Restaurant]:
    """Return all restaurants matching structured prefs (no top-K truncation)."""
    return [r for r in restaurants if _matches(r, preferences)]


def select_top_k(restaurants: list[Restaurant], k: int) -> list[Restaurant]:
    """Take up to ``k`` restaurants: rating desc, then cost asc, then name (F04, F10).

    ``k <= 0`` yields an empty list. Never returns more than ``k`` items.
    """
    if k <= 0:
        return []
    ordered = sorted(restaurants, key=_rank_key)
    return ordered[:k]


def _matches(restaurant: Restaurant, preferences: UserPreferences) -> bool:
    location = _normalize_pref_text(preferences.location)
    if location is not None and not _location_matches(restaurant.location, location):
        return False

    budget = _normalize_budget(preferences.budget)
    if budget is not None:
        if restaurant.budget_band is None or restaurant.budget_band != budget:
            return False

    cuisine_tokens = _normalize_pref_cuisine(preferences.cuisine)
    if cuisine_tokens and not _cuisine_matches(restaurant.cuisine, cuisine_tokens):
        return False

    min_rating = preferences.min_rating
    if min_rating is not None:
        if restaurant.rating is None or restaurant.rating < min_rating:
            return False

    # additional_notes intentionally ignored for hard filtering (F08)
    return True


def _location_matches(restaurant_location: str, preferred: str) -> bool:
    """Case-insensitive substring match on trimmed location (F05).

    Empty restaurant location cannot satisfy a location preference (D05).
    """
    haystack = (restaurant_location or "").strip().casefold()
    if not haystack:
        return False
    return preferred.casefold() in haystack


def _cuisine_matches(restaurant_cuisines: list[str], preferred_tokens: list[str]) -> bool:
    """True if any preferred cuisine token equals any restaurant cuisine token (F06)."""
    available = {c.casefold() for c in restaurant_cuisines if c}
    return any(token in available for token in preferred_tokens)


def _normalize_pref_text(value: str | None) -> str | None:
    if value is None:
        return None
    text = value.strip()
    if not text or _is_punctuation_only(text):
        return None
    return text


def _normalize_pref_cuisine(value: str | None) -> list[str]:
    text = _normalize_pref_text(value)
    if text is None:
        return []
    return normalize_cuisine(text)


def _normalize_budget(value: BudgetBand | str | None) -> BudgetBand | None:
    """Canonicalize budget enum; unknown values are treated as unset (P12)."""
    if value is None:
        return None
    normalized = str(value).strip().casefold()
    if normalized in _VALID_BUDGETS:
        return normalized  # type: ignore[return-value]
    return None


def _is_punctuation_only(text: str) -> bool:
    return not any(ch.isalnum() for ch in text)


def _rank_key(restaurant: Restaurant) -> tuple:
    """Sort key: rated first (desc), then cost asc, then name asc."""
    has_rating = 0 if restaurant.rating is not None else 1
    rating_desc = -(restaurant.rating or 0.0)
    if isinstance(restaurant.cost, (int, float)):
        cost_asc = float(restaurant.cost)
    else:
        cost_asc = float("inf")
    return (has_rating, rating_desc, cost_asc, restaurant.name.casefold())
