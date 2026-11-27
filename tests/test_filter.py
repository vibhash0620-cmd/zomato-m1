"""Unit tests for structured candidate filtering (Phase 2)."""

from __future__ import annotations

import pytest

from src.models.domain import Restaurant, UserPreferences
from src.services.filter import apply_filters, filter_candidates, select_top_k


def _r(
    id: str,
    *,
    name: str | None = None,
    location: str = "Koramangala",
    cuisine: list[str] | None = None,
    cost: float | None = 500.0,
    budget_band: str | None = "medium",
    rating: float | None = 4.0,
) -> Restaurant:
    return Restaurant(
        id=id,
        name=name or id,
        location=location,
        cuisine=cuisine or ["north indian"],
        cost=cost,
        budget_band=budget_band,  # type: ignore[arg-type]
        rating=rating,
        extra=None,
    )


FIXTURES = [
    _r("a", name="Alpha", location="Koramangala", cuisine=["north indian", "chinese"], cost=250, budget_band="low", rating=4.5),
    _r("b", name="Beta", location="Indiranagar", cuisine=["italian"], cost=600, budget_band="medium", rating=4.2),
    _r("c", name="Gamma", location="Koramangala", cuisine=["chinese"], cost=900, budget_band="high", rating=3.8),
    _r("d", name="Delta", location="Whitefield", cuisine=["north indian"], cost=200, budget_band="low", rating=None),
    _r("e", name="Epsilon", location="", cuisine=["thai"], cost=None, budget_band=None, rating=4.0),
    _r("f", name="Zeta", location="Bangalore", cuisine=["italian", "continental"], cost=550, budget_band="medium", rating=4.2),
]


def test_all_prefs_null_returns_all_then_top_k():
    prefs = UserPreferences()
    result = filter_candidates(FIXTURES, prefs, top_k=10)
    assert len(result) == len(FIXTURES)


def test_only_notes_does_not_hard_filter():
    prefs = UserPreferences(additional_notes="want quiet italian place in HSR")
    result = apply_filters(FIXTURES, prefs)
    assert len(result) == len(FIXTURES)


def test_location_filter_contains_casefold():
    prefs = UserPreferences(location="koramangala")
    ids = {r.id for r in apply_filters(FIXTURES, prefs)}
    assert ids == {"a", "c"}


def test_location_blank_or_punctuation_treated_as_unset():
    assert len(apply_filters(FIXTURES, UserPreferences(location="   "))) == len(FIXTURES)
    assert len(apply_filters(FIXTURES, UserPreferences(location="..."))) == len(FIXTURES)


def test_empty_restaurant_location_excluded_when_pref_set():
    prefs = UserPreferences(location="Koramangala")
    assert "e" not in {r.id for r in apply_filters(FIXTURES, prefs)}


def test_budget_filter_and_case_variants():
    prefs = UserPreferences(budget="LOW")  # type: ignore[arg-type]
    ids = {r.id for r in apply_filters(FIXTURES, prefs)}
    assert ids == {"a", "d"}


def test_missing_budget_band_excluded_from_budget_filter():
    prefs = UserPreferences(budget="medium")
    ids = {r.id for r in apply_filters(FIXTURES, prefs)}
    assert "e" not in ids
    assert ids == {"b", "f"}


def test_cuisine_match_among_many_tokens():
    prefs = UserPreferences(cuisine="Chinese")
    ids = {r.id for r in apply_filters(FIXTURES, prefs)}
    assert ids == {"a", "c"}


def test_cuisine_whitespace_treated_as_unset():
    prefs = UserPreferences(cuisine="  ")
    assert len(apply_filters(FIXTURES, prefs)) == len(FIXTURES)


def test_min_rating_inclusive_and_excludes_missing():
    prefs = UserPreferences(min_rating=4.2)
    ids = {r.id for r in apply_filters(FIXTURES, prefs)}
    assert ids == {"a", "b", "f"}
    assert "d" not in ids  # missing rating
    assert "c" not in ids  # 3.8 < 4.2


def test_combined_filters():
    prefs = UserPreferences(location="Koramangala", cuisine="chinese", min_rating=4.0)
    ids = {r.id for r in apply_filters(FIXTURES, prefs)}
    assert ids == {"a"}


def test_no_match_returns_empty():
    prefs = UserPreferences(location="HSR", cuisine="ethiopian", budget="low", min_rating=4.9)
    assert apply_filters(FIXTURES, prefs) == []
    assert filter_candidates(FIXTURES, prefs, top_k=5) == []


def test_partial_pref_location_only():
    prefs = UserPreferences(location="Indiranagar")
    ids = [r.id for r in apply_filters(FIXTURES, prefs)]
    assert ids == ["b"]


def test_top_k_never_exceeds_limit():
    prefs = UserPreferences()
    result = filter_candidates(FIXTURES, prefs, top_k=2)
    assert len(result) == 2


def test_top_k_smaller_than_matches_returns_all_matches():
    prefs = UserPreferences(location="Indiranagar")
    result = filter_candidates(FIXTURES, prefs, top_k=10)
    assert len(result) == 1
    assert result[0].id == "b"


def test_top_k_orders_by_rating_then_cost_then_name():
    # b and f both 4.2; f cost 550 < b cost 600 → f before b after a (4.5)
    prefs = UserPreferences()
    result = select_top_k(FIXTURES, 3)
    assert [r.id for r in result] == ["a", "f", "b"]


def test_top_k_zero_or_negative_returns_empty():
    assert select_top_k(FIXTURES, 0) == []
    assert select_top_k(FIXTURES, -1) == []


def test_location_substring_rule_is_contains():
    """Documented rule (F05): preferred location is a casefold substring."""
    prefs = UserPreferences(location="Bang")
    ids = {r.id for r in apply_filters(FIXTURES, prefs)}
    assert ids == {"f"}
