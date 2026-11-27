"""Unit tests for Streamlit preference parsing (Phase 5)."""

from __future__ import annotations

from src.ui.preferences import PreferenceFormData, parse_preferences


def test_any_and_blank_fields_become_unset() -> None:
    result = parse_preferences(
        PreferenceFormData(
            location="Any",
            cuisine="Any",
            budget="Any",
            min_rating=0.0,
            top_n=5,
            additional_notes="  ",
        )
    )
    assert result.ok
    assert result.preferences is not None
    assert result.preferences.location is None
    assert result.preferences.cuisine is None
    assert result.preferences.budget is None
    assert result.preferences.min_rating is None
    assert result.preferences.additional_notes is None
    assert result.top_n == 5


def test_budget_normalized_and_invalid_rejected() -> None:
    ok = parse_preferences(PreferenceFormData(budget="MEDIUM", top_n=3))
    assert ok.ok
    assert ok.preferences is not None
    assert ok.preferences.budget == "medium"

    bad = parse_preferences(PreferenceFormData(budget="cheap", top_n=3))
    assert not bad.ok
    assert any("Budget" in e for e in bad.errors)


def test_min_rating_slider_semantics() -> None:
    off = parse_preferences(PreferenceFormData(min_rating=0.0, top_n=5))
    assert off.ok
    assert off.preferences is not None
    assert off.preferences.min_rating is None

    high = parse_preferences(PreferenceFormData(min_rating=5.5, top_n=5))
    assert not high.ok

    good = parse_preferences(PreferenceFormData(min_rating=4.0, top_n=5))
    assert good.ok
    assert good.preferences is not None
    assert good.preferences.min_rating == 4.0


def test_top_n_bounds() -> None:
    bad_low = parse_preferences(PreferenceFormData(top_n=0))
    assert not bad_low.ok

    bad_high = parse_preferences(PreferenceFormData(top_n=25))
    assert not bad_high.ok

    good = parse_preferences(PreferenceFormData(top_n=6))
    assert good.ok
    assert good.top_n == 6


def test_location_and_optional_cuisine() -> None:
    result = parse_preferences(
        PreferenceFormData(location="Koramangala", cuisine="Any", min_rating=4.0, top_n=6)
    )
    assert result.ok
    assert result.preferences is not None
    assert result.preferences.location == "Koramangala"
    assert result.preferences.cuisine is None
    assert result.preferences.min_rating == 4.0
    assert result.top_n == 6
