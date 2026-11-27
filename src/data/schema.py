"""Field extraction and normalization for Zomato Hugging Face rows."""

from __future__ import annotations

import hashlib
import re
from typing import Any, Mapping

from src.models.domain import BudgetBand, Restaurant

# Common separators in multi-cuisine strings (D09)
_CUISINE_SPLIT = re.compile(r"[,/|]+")
# Strip currency symbols and whitespace noise from cost strings
_COST_NOISE = re.compile(r"[₹$€£,\s]")
# Leading numeric value, optionally as a range start ("500-1000")
_COST_NUMBER = re.compile(r"(\d+(?:\.\d+)?)")
# Ratings like "4.1/5", "4.1", "NEW", "-"
_RATING_NUMBER = re.compile(r"(\d+(?:\.\d+)?)")


def normalize_cuisine(raw: Any) -> list[str]:
    """Split multi-cuisine strings, trim, and case-fold for matching (D09, D10)."""
    if raw is None:
        return []
    if isinstance(raw, (list, tuple)):
        tokens: list[str] = []
        for item in raw:
            tokens.extend(normalize_cuisine(item))
        return _dedupe_preserve(tokens)

    text = str(raw).strip()
    if not text or text.lower() in {"nan", "none", "null"}:
        return []

    parts = _CUISINE_SPLIT.split(text)
    return _dedupe_preserve(p.strip().casefold() for p in parts if p.strip())


def parse_cost(raw: Any) -> float | None:
    """Parse cost; supports commas, currency, and ranges like '500-1000' (D07).

    For ranges, the lower bound is used as the representative cost.
    """
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        value = float(raw)
        return value if value >= 0 else None

    text = str(raw).strip()
    if not text or text.lower() in {"nan", "none", "null", "n/a", "-", "na"}:
        return None

    cleaned = _COST_NOISE.sub("", text)
    # Ranges may still contain '-' after removing commas/currency
    match = _COST_NUMBER.search(cleaned.replace("–", "-"))
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def budget_band_from_cost(
    cost: float | None,
    *,
    low_max: int,
    medium_max: int,
) -> BudgetBand | None:
    """Map numeric cost → low / medium / high.

    Inclusive upper bounds: cost <= low_max → low;
    low_max < cost <= medium_max → medium; else high (D08).
    Unknown/unparsable cost → None (excluded from budget filter).
    """
    if cost is None:
        return None
    if low_max > medium_max:
        raise ValueError(
            f"Invalid budget thresholds: low_max ({low_max}) > medium_max ({medium_max})"
        )
    if cost <= low_max:
        return "low"
    if cost <= medium_max:
        return "medium"
    return "high"


def parse_rating(raw: Any) -> float | None:
    """Parse rating; 'NEW', '-', '', and non-numeric → None (D06)."""
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        value = float(raw)
        return value if value >= 0 else None

    text = str(raw).strip()
    if not text or text.upper() in {"NEW", "-", "NAN", "NONE", "NULL", "N/A", "NA"}:
        return None

    # Prefer the number before '/5' when present
    if "/" in text:
        left = text.split("/", 1)[0].strip()
        match = _RATING_NUMBER.fullmatch(left) or _RATING_NUMBER.search(left)
    else:
        match = _RATING_NUMBER.search(text)

    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def normalize_location(raw: Any) -> str:
    """Trim location; empty / null-like → empty string (D05)."""
    if raw is None:
        return ""
    text = str(raw).strip()
    if not text or text.lower() in {"nan", "none", "null"}:
        return ""
    return text


def normalize_name(raw: Any) -> str | None:
    """Return trimmed name, or None if missing/blank (D04)."""
    if raw is None:
        return None
    text = str(raw).strip()
    if not text or text.lower() in {"nan", "none", "null"}:
        return None
    return text


def row_to_restaurant(
    row: Mapping[str, Any],
    *,
    index: int,
    low_max: int,
    medium_max: int,
) -> Restaurant | None:
    """Convert a raw HF row into a Restaurant, or None if unusable (no name)."""
    name = normalize_name(_get(row, "name"))
    if name is None:
        return None

    cost = parse_cost(
        _get(row, "approx_cost(for two people)", "approx_cost", "cost", "average_cost")
    )
    rating = parse_rating(_get(row, "rate", "rating", "aggregate_rating"))
    location = normalize_location(_get(row, "location"))
    cuisine = normalize_cuisine(_get(row, "cuisines", "cuisine"))

    restaurant_id = _stable_id(row, index=index, name=name, location=location)

    extra: dict[str, Any] = {}
    for key in (
        "url",
        "address",
        "online_order",
        "book_table",
        "votes",
        "rest_type",
        "dish_liked",
        "listed_in(type)",
        "listed_in(city)",
        "phone",
    ):
        value = _get(row, key)
        if value is not None and str(value).strip() not in {"", "[]", "nan"}:
            extra[key] = value

    return Restaurant(
        id=restaurant_id,
        name=name,
        location=location,
        cuisine=cuisine,
        cost=cost,
        budget_band=budget_band_from_cost(cost, low_max=low_max, medium_max=medium_max),
        rating=rating,
        extra=extra or None,
    )


def _get(row: Mapping[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in row:
            return row[key]
    return None


def _stable_id(
    row: Mapping[str, Any],
    *,
    index: int,
    name: str,
    location: str,
) -> str:
    url = _get(row, "url")
    if url and str(url).strip():
        digest = hashlib.sha1(str(url).strip().encode("utf-8")).hexdigest()[:12]
        return f"r-{digest}"
    digest = hashlib.sha1(f"{index}|{name}|{location}".encode("utf-8")).hexdigest()[:8]
    return f"r-{index:06d}-{digest}"


def _dedupe_preserve(items) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out
