"""Integration-style tests for the recommend orchestrator (offline, no HF/LLM)."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.config import Config
from src.models.domain import Restaurant, UserPreferences
from src.services.recommend import recommend


def _config(**overrides) -> Config:
    base = dict(
        hf_dataset_id="unused/local-fixture",
        dataset_cache_dir=Path(".cache/test-unused"),
        llm_api_key=None,
        llm_base_url="https://api.groq.com/openai/v1",
        llm_model="openai/gpt-oss-20b",
        llm_temperature=0.2,
        llm_max_tokens=1024,
        top_k_candidates=20,
        top_n_results=5,
        budget_low_max=300,
        budget_medium_max=700,
    )
    base.update(overrides)
    return Config(**base)


FIXTURES = [
    Restaurant(
        id="a",
        name="Alpha",
        location="Koramangala",
        cuisine=["north indian", "chinese"],
        cost=250.0,
        budget_band="low",
        rating=4.5,
    ),
    Restaurant(
        id="b",
        name="Beta",
        location="Indiranagar",
        cuisine=["italian"],
        cost=600.0,
        budget_band="medium",
        rating=4.2,
    ),
    Restaurant(
        id="c",
        name="Gamma",
        location="Koramangala",
        cuisine=["chinese"],
        cost=900.0,
        budget_band="high",
        rating=3.8,
    ),
    Restaurant(
        id="f",
        name="Zeta",
        location="Bangalore",
        cuisine=["italian", "continental"],
        cost=550.0,
        budget_band="medium",
        rating=4.2,
    ),
]


def test_recommend_returns_ordered_results_from_filtered_data():
    prefs = UserPreferences(location="Koramangala")
    result = recommend(prefs, restaurants=FIXTURES, config=_config(top_n_results=5))

    assert [item.restaurant.id for item in result.items] == ["a", "c"]
    assert result.items[0].rank == 1
    assert result.items[1].rank == 2
    assert result.items[0].explanation  # template explanation present


def test_recommend_offline_without_api_key_uses_fallback_meta():
    prefs = UserPreferences(cuisine="italian")
    cfg = _config(llm_api_key=None, top_n_results=5)
    assert cfg.llm_configured is False

    result = recommend(prefs, restaurants=FIXTURES, config=cfg)

    assert result.meta.used_fallback is True
    assert result.meta.sent_to_llm == 0
    assert result.meta.filtered_count == 2
    assert [item.restaurant.id for item in result.items] == ["f", "b"]


def test_recommend_respects_top_n():
    prefs = UserPreferences()
    result = recommend(prefs, restaurants=FIXTURES, config=_config(top_n_results=2))

    assert len(result.items) == 2
    assert [item.restaurant.id for item in result.items] == ["a", "f"]
    assert result.meta.filtered_count == len(FIXTURES)
    assert result.meta.used_fallback is True
    assert result.meta.sent_to_llm == 0


def test_recommend_empty_filter_skips_llm_and_returns_message():
    prefs = UserPreferences(location="HSR Layout", cuisine="ethiopian")
    result = recommend(prefs, restaurants=FIXTURES, config=_config())

    assert result.items == []
    assert result.meta.filtered_count == 0
    assert result.meta.sent_to_llm == 0
    assert result.meta.used_fallback is True
    assert result.summary is not None
    assert "No restaurants matched" in result.summary


def test_recommend_stable_ordering_for_same_inputs():
    prefs = UserPreferences(budget="medium")
    cfg = _config(top_n_results=5)
    first = recommend(prefs, restaurants=FIXTURES, config=cfg)
    second = recommend(prefs, restaurants=FIXTURES, config=cfg)
    assert [i.restaurant.id for i in first.items] == [i.restaurant.id for i in second.items]


def test_recommend_top_n_greater_than_filtered_returns_all():
    prefs = UserPreferences(location="Indiranagar")
    result = recommend(prefs, restaurants=FIXTURES, config=_config(top_n_results=10))
    assert len(result.items) == 1
    assert result.items[0].restaurant.id == "b"
