"""HTML component output (no Streamlit runtime needed)."""

from src.models.domain import Recommendation, Restaurant
from src.ui import components as c


def _restaurant(**overrides) -> Restaurant:
    base = dict(
        id="1",
        name="Spice <Hub>",
        location="Koramangala",
        cuisine=["chinese", "thai"],
        cost=800,
        budget_band="medium",
        rating=4.3,
    )
    base.update(overrides)
    return Restaurant(**base)


def test_card_escapes_and_has_no_blank_lines() -> None:
    html = c.recommendation_card_html(
        Recommendation(restaurant=_restaurant(), rank=1, explanation="Great <b>fit</b>")
    )
    assert "Spice &lt;Hub&gt;" in html
    assert "&lt;b&gt;fit" in html
    assert "<b>" not in html
    assert "\n" not in html
    assert "Top match" in html
    assert "4.3" in html and "₹₹ Medium" in html


def test_card_handles_missing_fields() -> None:
    html = c.recommendation_card_html(
        Recommendation(
            restaurant=_restaurant(rating=None, cost=None, budget_band=None, cuisine=[]),
            rank=2,
            explanation="",
        )
    )
    assert "No explanation available." in html
    assert "Cost unavailable" in html
    assert "Top match" not in html


def test_empty_state_and_meta_bar() -> None:
    assert "0 direct matches" in c.empty_state_html("none", filtered=0, sent_to_llm=0)
    assert "Rating fallback" in c.meta_bar_html(
        shown=3, filtered=10, sent_to_llm=5, fallback=True
    )
    assert "AI ranked" in c.meta_bar_html(shown=3, filtered=10, sent_to_llm=5, fallback=False)
