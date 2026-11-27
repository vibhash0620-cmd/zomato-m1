"""Tests for LLM JSON parsing, mapping, and mocked Groq ranking."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.config import Config
from src.models.domain import Restaurant, UserPreferences
from src.services.llm import (
    LLMError,
    map_llm_items_to_recommendations,
    parse_rank_response,
    rank_with_llm,
)
from src.services.prompt import MAX_NOTES_CHARS, build_messages, build_user_prompt
from src.services.recommend import recommend


def _config(**overrides) -> Config:
    base = dict(
        hf_dataset_id="unused/local-fixture",
        dataset_cache_dir=Path(".cache/test-unused"),
        llm_api_key="test-key",
        llm_base_url="https://api.groq.com/openai/v1",
        llm_model="openai/gpt-oss-20b",
        llm_temperature=0.2,
        llm_max_tokens=1024,
        top_k_candidates=20,
        top_n_results=3,
        budget_low_max=300,
        budget_medium_max=700,
    )
    base.update(overrides)
    return Config(**base)


CANDIDATES = [
    Restaurant(
        id="a",
        name="Alpha",
        location="Koramangala",
        cuisine=["chinese"],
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
]


class ScriptedClient:
    """Returns scripted completions; records call count."""

    def __init__(self, responses: list[str | Exception]) -> None:
        self.responses = list(responses)
        self.calls = 0
        self.messages_seen: list[list[dict[str, str]]] = []

    def complete(self, *, messages, model, temperature, max_tokens) -> str:
        self.calls += 1
        self.messages_seen.append(messages)
        if not self.responses:
            raise LLMError("No scripted responses left")
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def test_parse_valid_json():
    raw = '{"summary": "Great picks", "items": [{"id": "a", "rank": 1, "explanation": "Best fit"}]}'
    data = parse_rank_response(raw)
    assert data["summary"] == "Great picks"
    assert len(data["items"]) == 1


def test_parse_markdown_fenced_json():
    raw = """Here you go:
```json
{"summary": null, "items": [{"id": "b", "rank": 1, "explanation": "Nice Italian"}]}
```
"""
    data = parse_rank_response(raw)
    assert data["items"][0]["id"] == "b"


def test_parse_malformed_json_raises():
    with pytest.raises(LLMError, match="Malformed JSON"):
        parse_rank_response('{"summary": "x", "items": [}')


def test_parse_missing_items_raises():
    with pytest.raises(LLMError, match="missing 'items'"):
        parse_rank_response('{"summary": "x"}')


def test_map_drops_unknown_ids_and_renormalizes_rank():
    items = [
        {"id": "invented", "rank": 1, "explanation": "fake"},
        {"id": "c", "rank": 2, "explanation": "solid chinese"},
        {"name": "Alpha", "rank": 3, "explanation": "top rated"},
    ]
    mapped = map_llm_items_to_recommendations(items, CANDIDATES, top_n=5)
    assert [m.restaurant.id for m in mapped] == ["c", "a"]
    assert [m.rank for m in mapped] == [1, 2]


def test_map_truncates_to_top_n_and_fills_empty_explanation():
    items = [
        {"id": "a", "rank": 1, "explanation": "one"},
        {"id": "b", "rank": 2, "explanation": ""},
        {"id": "c", "rank": 3, "explanation": "three"},
    ]
    mapped = map_llm_items_to_recommendations(items, CANDIDATES, top_n=2)
    assert len(mapped) == 2
    assert mapped[1].explanation == "No explanation available."


def test_rank_with_llm_happy_path():
    client = ScriptedClient(
        [
            '{"summary": "Chinese favorites", "items": ['
            '{"id": "a", "rank": 1, "explanation": "Highest rated Chinese in area"},'
            '{"id": "c", "rank": 2, "explanation": "Also Chinese nearby"}'
            "]}"
        ]
    )
    outcome = rank_with_llm(
        CANDIDATES,
        UserPreferences(cuisine="chinese"),
        config=_config(),
        client=client,
    )
    assert outcome.summary == "Chinese favorites"
    assert [i.restaurant.id for i in outcome.items] == ["a", "c"]
    assert outcome.items[0].explanation
    assert client.calls == 1


def test_rank_with_llm_retries_then_succeeds():
    client = ScriptedClient(
        [
            "not json at all",
            '{"summary": null, "items": [{"id": "b", "rank": 1, "explanation": "Italian match"}]}',
        ]
    )
    outcome = rank_with_llm(
        CANDIDATES,
        UserPreferences(cuisine="italian"),
        config=_config(),
        client=client,
        max_attempts=2,
    )
    assert outcome.items[0].restaurant.id == "b"
    assert client.calls == 2


def test_rank_with_llm_empty_items_fails_after_retry():
    client = ScriptedClient(
        [
            '{"summary": "x", "items": []}',
            '{"summary": "x", "items": []}',
        ]
    )
    with pytest.raises(LLMError):
        rank_with_llm(
            CANDIDATES,
            UserPreferences(),
            config=_config(),
            client=client,
            max_attempts=2,
        )
    assert client.calls == 2


def test_recommend_happy_path_uses_llm_meta():
    client = ScriptedClient(
        [
            '{"summary": "Best fits", "items": ['
            '{"id": "a", "rank": 1, "explanation": "Great Chinese pick"}'
            "]}"
        ]
    )
    result = recommend(
        UserPreferences(location="Koramangala", cuisine="chinese"),
        restaurants=CANDIDATES,
        config=_config(top_n_results=3),
        llm_client=client,
    )
    assert result.meta.used_fallback is False
    assert result.meta.sent_to_llm == 2  # a and c match filters
    assert result.meta.filtered_count == 2
    assert result.items[0].restaurant.id == "a"
    assert result.items[0].explanation == "Great Chinese pick"


def test_recommend_llm_failure_falls_back():
    client = ScriptedClient([LLMError("boom"), LLMError("boom again")])
    result = recommend(
        UserPreferences(location="Koramangala"),
        restaurants=CANDIDATES,
        config=_config(top_n_results=5),
        llm_client=client,
    )
    assert result.meta.used_fallback is True
    assert result.meta.sent_to_llm == 2
    assert [i.restaurant.id for i in result.items] == ["a", "c"]
    assert "ranked by rating" in (result.summary or "").lower()


def test_prompt_only_includes_candidates_not_full_catalog():
    prefs = UserPreferences(additional_notes="x" * (MAX_NOTES_CHARS + 50))
    prompt = build_user_prompt(prefs, CANDIDATES[:1], top_n=2)
    assert "Alpha" in prompt
    assert "Beta" not in prompt
    assert len(prefs.additional_notes) > MAX_NOTES_CHARS
    # truncated notes appear in prompt payload
    assert "x" * MAX_NOTES_CHARS in prompt
    assert "x" * (MAX_NOTES_CHARS + 1) not in prompt

    messages = build_messages(prefs, CANDIDATES[:1], top_n=2)
    assert messages[0]["role"] == "system"
    assert "ONLY the provided candidates" in messages[0]["content"]
