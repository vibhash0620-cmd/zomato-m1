"""Form input → validated ``UserPreferences`` (Phase 5)."""

from __future__ import annotations

from dataclasses import dataclass

from src.models.domain import BudgetBand, UserPreferences
from src.services.prompt import MAX_NOTES_CHARS
from src.ui.catalog import is_any

_VALID_BUDGETS: frozenset[str] = frozenset({"low", "medium", "high"})
_RATING_MIN = 0.0
_RATING_MAX = 5.0
_TOP_N_MIN = 1
_TOP_N_MAX = 20


@dataclass(frozen=True)
class PreferenceFormData:
    """Raw values collected from the Streamlit form."""

    location: str = "Any"
    budget: str = "Any"
    cuisine: str = "Any"
    min_rating: float | None = None
    top_n: int | None = None
    additional_notes: str = ""


@dataclass(frozen=True)
class PreferenceParseResult:
    preferences: UserPreferences | None
    top_n: int | None
    errors: list[str]

    @property
    def ok(self) -> bool:
        return self.preferences is not None and not self.errors


def parse_preferences(form: PreferenceFormData) -> PreferenceParseResult:
    """Validate and normalize form fields into ``UserPreferences``.

    ``Any`` / blank location, cuisine, budget, and notes become unset.
    Slider value ``0`` means no minimum rating filter.
    ``top_n`` must be an integer in [1, 20] when provided.
    """
    errors: list[str] = []

    location = None if is_any(form.location) else _blank_to_none(form.location)
    cuisine = None if is_any(form.cuisine) else _blank_to_none(form.cuisine)
    notes = _blank_to_none(form.additional_notes)
    if notes is not None and len(notes) > MAX_NOTES_CHARS:
        notes = notes[:MAX_NOTES_CHARS]

    budget = _parse_budget(form.budget, errors)
    min_rating = _parse_min_rating(form.min_rating, errors)
    top_n = _parse_top_n(form.top_n, errors)

    if errors:
        return PreferenceParseResult(preferences=None, top_n=None, errors=errors)

    return PreferenceParseResult(
        preferences=UserPreferences(
            location=location,
            budget=budget,
            cuisine=cuisine,
            min_rating=min_rating,
            additional_notes=notes,
        ),
        top_n=top_n,
        errors=[],
    )


def _blank_to_none(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _parse_budget(raw: str, errors: list[str]) -> BudgetBand | None:
    label = (raw or "").strip()
    if not label or is_any(label):
        return None
    normalized = label.lower()
    if normalized not in _VALID_BUDGETS:
        errors.append('Budget must be "low", "medium", "high", or Any.')
        return None
    return normalized  # type: ignore[return-value]


def _parse_min_rating(
    value: float | None,
    errors: list[str],
) -> float | None:
    if value is None:
        return None
    try:
        rating = float(value)
    except (TypeError, ValueError):
        errors.append("Minimum rating must be a number between 0 and 5.")
        return None
    if rating < _RATING_MIN or rating > _RATING_MAX:
        errors.append("Minimum rating must be a number between 0 and 5.")
        return None
    # 0 on the slider means "no minimum" (matches empty/optional filter).
    if rating <= 0:
        return None
    return rating


def _parse_top_n(value: int | None, errors: list[str]) -> int | None:
    if value is None:
        return None
    try:
        count = int(value)
    except (TypeError, ValueError):
        errors.append("How many recommendations must be a whole number between 1 and 20.")
        return None
    if count < _TOP_N_MIN or count > _TOP_N_MAX:
        errors.append("How many recommendations must be a whole number between 1 and 20.")
        return None
    return count
