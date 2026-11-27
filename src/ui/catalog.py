"""Catalog-derived dropdown options for the Streamlit form."""

from __future__ import annotations

from src.models.domain import Restaurant

_ANY = "Any"


def location_options(restaurants: list[Restaurant]) -> list[str]:
    """Sorted unique locations with an Any sentinel first."""
    values = sorted(
        {r.location.strip() for r in restaurants if r.location and r.location.strip()},
        key=str.casefold,
    )
    return [_ANY, *values]


def cuisine_options(restaurants: list[Restaurant]) -> list[str]:
    """Sorted unique cuisine labels (title case) with an Any sentinel first."""
    raw = {
        token.strip()
        for restaurant in restaurants
        for token in restaurant.cuisine
        if token and token.strip()
    }
    # Prefer stable title-case labels for the dropdown.
    labels = sorted({token.title() for token in raw}, key=str.casefold)
    return [_ANY, *labels]


def is_any(value: str | None) -> bool:
    return value is None or value.strip().casefold() == _ANY.casefold()
