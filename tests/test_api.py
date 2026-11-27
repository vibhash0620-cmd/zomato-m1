"""HTTP API tests with an in-memory catalog (no Hugging Face, no LLM)."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from src.api import main as api
from src.config import settings
from src.models.domain import Restaurant


def _r(i: str, name: str, loc: str, cuisine: list[str], cost: int, band: str, rating: float) -> Restaurant:
    return Restaurant(
        id=i,
        name=name,
        location=loc,
        cuisine=cuisine,
        cost=cost,
        budget_band=band,  # type: ignore[arg-type]
        rating=rating,
    )


CATALOG = [
    _r("1", "Belgian Waffle Factory", "Brigade Road", ["desserts"], 400, "low", 4.9),
    _r("2", "Spice Hub", "Koramangala", ["chinese", "thai"], 800, "medium", 4.3),
    _r("3", "Pasta Lane", "Koramangala", ["italian"], 1500, "high", 4.1),
]


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(api.state, "restaurants", CATALOG)
    monkeypatch.setattr(api.state, "locations", ["Brigade Road", "Koramangala"])
    monkeypatch.setattr(api.state, "cuisines", ["Chinese", "Desserts", "Italian", "Thai"])
    # Force the deterministic fallback so tests never hit the network.
    monkeypatch.setattr(api.state, "config", replace(settings, llm_api_key=None, top_n_results=5))
    # No lifespan: TestClient is used without the context manager.
    return TestClient(api.app)


def test_health(client: TestClient) -> None:
    assert client.get("/api/health").json() == {"status": "ok"}


def test_status_reports_fallback_mode(client: TestClient) -> None:
    body = client.get("/api/status").json()
    assert body["llm_configured"] is False
    assert body["model"] is None
    assert body["catalog_size"] == 3


def test_options_exclude_any_sentinel(client: TestClient) -> None:
    body = client.get("/api/options").json()
    assert "Any" not in body["locations"]
    assert "Any" not in body["cuisines"]
    assert body["budgets"] == ["low", "medium", "high"]
    assert body["defaults"]["min_rating"] == 4.0


def test_recommendations_ranked_by_rating(client: TestClient) -> None:
    res = client.post("/api/recommendations", json={"location": "Any", "budget": "Any", "cuisine": "Any"})
    assert res.status_code == 200
    body = res.json()
    names = [item["restaurant"]["name"] for item in body["items"]]
    assert names == ["Belgian Waffle Factory", "Spice Hub", "Pasta Lane"]
    assert [i["rank"] for i in body["items"]] == [1, 2, 3]
    assert body["meta"]["used_fallback"] is True
    assert body["meta"]["filtered_count"] == 3


def test_structured_filters_apply(client: TestClient) -> None:
    body = client.post(
        "/api/recommendations",
        json={"location": "Koramangala", "budget": "medium", "min_rating": 4.0},
    ).json()
    assert [i["restaurant"]["name"] for i in body["items"]] == ["Spice Hub"]


def test_no_match_returns_empty_items(client: TestClient) -> None:
    body = client.post("/api/recommendations", json={"budget": "low", "min_rating": 5.0}).json()
    assert body["items"] == []
    assert body["meta"]["filtered_count"] == 0


def test_top_n_limits_results(client: TestClient) -> None:
    body = client.post("/api/recommendations", json={"top_n": 1}).json()
    assert len(body["items"]) == 1


def test_invalid_budget_is_rejected(client: TestClient) -> None:
    res = client.post("/api/recommendations", json={"budget": "luxury"})
    assert res.status_code == 422
    assert "errors" in res.json()


def test_out_of_range_rating_is_rejected_by_schema(client: TestClient) -> None:
    res = client.post("/api/recommendations", json={"min_rating": 9})
    assert res.status_code == 422


def test_catalog_unavailable_returns_503(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(api.state, "restaurants", [])
    res = TestClient(api.app).get("/api/options")
    assert res.status_code == 503
