"""Tests for dataset loading and disk/memory cache."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.config import Config
from src.data.loader import (
    DatasetLoadError,
    clear_memory_cache,
    load_restaurants,
)
from src.models.domain import Restaurant


def _make_config(tmp_path: Path, **overrides) -> Config:
    base = dict(
        hf_dataset_id="ManikaSaini/zomato-restaurant-recommendation",
        dataset_cache_dir=tmp_path / "cache",
        llm_api_key=None,
        llm_base_url="https://api.openai.com/v1",
        llm_model="gpt-4o-mini",
        llm_temperature=0.2,
        llm_max_tokens=1024,
        top_k_candidates=20,
        top_n_results=5,
        budget_low_max=300,
        budget_medium_max=700,
    )
    base.update(overrides)
    return Config(**base)


def _sample_restaurants() -> list[Restaurant]:
    return [
        Restaurant(
            id="r-1",
            name="Jalsa",
            location="Banashankari",
            cuisine=["north indian", "chinese"],
            cost=800.0,
            budget_band="high",
            rating=4.1,
            extra=None,
        )
    ]


def test_load_from_disk_cache_without_network(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    clear_memory_cache()
    cfg = _make_config(tmp_path)
    cache_dir = cfg.dataset_cache_dir
    cache_dir.mkdir(parents=True)
    payload = {
        "version": 1,
        "count": 1,
        "items": [
            {
                "id": "r-1",
                "name": "Jalsa",
                "location": "Banashankari",
                "cuisine": ["north indian"],
                "cost": 800.0,
                "budget_band": "high",
                "rating": 4.1,
                "extra": None,
            }
        ],
    }
    (cache_dir / "restaurants.json").write_text(json.dumps(payload), encoding="utf-8")

    def _fail_hf(*_args, **_kwargs):
        raise AssertionError("Hugging Face should not be called when cache is warm")

    monkeypatch.setattr("src.data.loader._load_from_huggingface", _fail_hf)

    first = load_restaurants(cfg, use_memory_cache=False)
    second = load_restaurants(cfg, use_memory_cache=False)

    assert len(first) == 1
    assert first[0].name == "Jalsa"
    assert first[0].rating == 4.1
    assert second[0].id == first[0].id


def test_corrupt_cache_triggers_reload(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    clear_memory_cache()
    cfg = _make_config(tmp_path)
    cache_dir = cfg.dataset_cache_dir
    cache_dir.mkdir(parents=True)
    (cache_dir / "restaurants.json").write_text("{not-json", encoding="utf-8")

    monkeypatch.setattr(
        "src.data.loader._load_from_huggingface",
        lambda _cfg: _sample_restaurants(),
    )

    result = load_restaurants(cfg, use_memory_cache=False)
    assert len(result) == 1
    assert (cache_dir / "restaurants.json").is_file()
    assert "Jalsa" in (cache_dir / "restaurants.json").read_text(encoding="utf-8")


def test_empty_dataset_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    clear_memory_cache()
    cfg = _make_config(tmp_path)
    monkeypatch.setattr("src.data.loader._load_from_huggingface", lambda _cfg: [])

    with pytest.raises(DatasetLoadError, match="no usable restaurants"):
        load_restaurants(cfg, force_reload=True, use_memory_cache=False)


def test_memory_cache_short_circuits(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    clear_memory_cache()
    cfg = _make_config(tmp_path)
    calls = {"n": 0}

    def _fake_hf(_cfg):
        calls["n"] += 1
        return _sample_restaurants()

    monkeypatch.setattr("src.data.loader._load_from_huggingface", _fake_hf)

    first = load_restaurants(cfg, force_reload=True, use_memory_cache=True)
    second = load_restaurants(cfg, use_memory_cache=True)

    assert calls["n"] == 1
    assert first[0].name == second[0].name
