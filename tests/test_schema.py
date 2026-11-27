"""Unit tests for field normalization and budget banding."""

from __future__ import annotations

import pytest

from src.data.schema import (
    budget_band_from_cost,
    normalize_cuisine,
    normalize_name,
    parse_cost,
    parse_rating,
    row_to_restaurant,
)


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("Italian, Chinese", ["italian", "chinese"]),
        ("North Indian/Chinese", ["north indian", "chinese"]),
        ("  ITALIAN  ", ["italian"]),
        ("italian | thai", ["italian", "thai"]),
        ("", []),
        (None, []),
        (["North Indian", " Chinese "], ["north indian", "chinese"]),
        ("Italian, Italian, Thai", ["italian", "thai"]),
    ],
)
def test_normalize_cuisine(raw, expected):
    assert normalize_cuisine(raw) == expected


@pytest.mark.parametrize(
    "raw,expected",
    [
        (300, 300.0),
        ("800", 800.0),
        ("1,200", 1200.0),
        ("₹500", 500.0),
        ("500-1000", 500.0),
        ("N/A", None),
        ("-", None),
        ("", None),
        (None, None),
        ("abc", None),
    ],
)
def test_parse_cost(raw, expected):
    assert parse_cost(raw) == expected


@pytest.mark.parametrize(
    "cost,expected",
    [
        (0, "low"),
        (300, "low"),  # inclusive low_max boundary
        (301, "medium"),
        (700, "medium"),  # inclusive medium_max boundary
        (701, "high"),
        (None, None),
    ],
)
def test_budget_band_boundaries(cost, expected):
    assert budget_band_from_cost(cost, low_max=300, medium_max=700) == expected


def test_budget_band_invalid_thresholds():
    with pytest.raises(ValueError, match="Invalid budget thresholds"):
        budget_band_from_cost(100, low_max=800, medium_max=300)


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("4.1/5", 4.1),
        ("3.8", 3.8),
        ("NEW", None),
        ("-", None),
        ("", None),
        (None, None),
        (4.5, 4.5),
        ("Rated 4.0", 4.0),
    ],
)
def test_parse_rating(raw, expected):
    assert parse_rating(raw) == expected


def test_normalize_name_missing():
    assert normalize_name(None) is None
    assert normalize_name("  ") is None
    assert normalize_name("Jalsa") == "Jalsa"


def test_row_to_restaurant_happy_path():
    row = {
        "url": "https://www.zomato.com/bangalore/jalsa",
        "name": "Jalsa",
        "location": "Banashankari",
        "cuisines": "North Indian, Mughlai, Chinese",
        "approx_cost(for two people)": "800",
        "rate": "4.1/5",
        "rest_type": "Casual Dining",
        "votes": 775,
    }
    restaurant = row_to_restaurant(row, index=0, low_max=300, medium_max=700)
    assert restaurant is not None
    assert restaurant.name == "Jalsa"
    assert restaurant.location == "Banashankari"
    assert restaurant.cuisine == ["north indian", "mughlai", "chinese"]
    assert restaurant.cost == 800.0
    assert restaurant.budget_band == "high"
    assert restaurant.rating == 4.1
    assert restaurant.extra is not None
    assert restaurant.extra["rest_type"] == "Casual Dining"
    assert restaurant.id.startswith("r-")


def test_row_missing_name_skipped():
    assert row_to_restaurant({"name": ""}, index=1, low_max=300, medium_max=700) is None


def test_row_missing_rating_and_cost():
    row = {
        "name": "Mystery Place",
        "location": "Koramangala",
        "cuisines": "Italian",
        "rate": "NEW",
        "approx_cost(for two people)": "N/A",
    }
    restaurant = row_to_restaurant(row, index=2, low_max=300, medium_max=700)
    assert restaurant is not None
    assert restaurant.rating is None
    assert restaurant.cost is None
    assert restaurant.budget_band is None
    assert restaurant.cuisine == ["italian"]
