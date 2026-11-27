"""Reusable HTML components for the Nocturne Gourmand UI.

Each function returns a compact HTML string (no blank lines / indentation) so
Streamlit's markdown renderer never mistakes it for a code block.
"""

from __future__ import annotations

from html import escape

from src.models.domain import Recommendation, Restaurant

_ICON_STAR = (
    '<svg class="ic" viewBox="0 0 24 24" width="15" height="15" fill="currentColor">'
    '<path d="M12 2l2.9 6.9 7.1.6-5.4 4.7 1.7 7.1L12 17.6 5.7 21.3l1.7-7.1L2 9.5l7.1-.6z"/></svg>'
)
_ICON_PIN = (
    '<svg class="ic" viewBox="0 0 24 24" width="14" height="14" fill="currentColor">'
    '<path d="M12 2a7 7 0 00-7 7c0 5.3 7 13 7 13s7-7.7 7-13a7 7 0 00-7-7zm0 9.5A2.5 2.5 0 119.5 9 2.5 2.5 0 0112 11.5z"/></svg>'
)
_ICON_SPARK = (
    '<svg class="ic" viewBox="0 0 24 24" width="13" height="13" fill="currentColor">'
    '<path d="M12 2l1.8 5.7L20 9.5l-5.2 3.8L16.5 20 12 16.3 7.5 20l1.7-6.7L4 9.5l6.2-1.8z"/></svg>'
)

_BUDGET_LABELS = {"low": "₹ Low", "medium": "₹₹ Medium", "high": "₹₹₹ High"}


def compact(html: str) -> str:
    """Strip indentation and blank lines from an HTML snippet."""
    return " ".join(line.strip() for line in html.splitlines() if line.strip())


def _text(value: object, default: str = "—") -> str:
    if value is None or value == "":
        return default
    return escape(" ".join(str(value).split()))


# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------


def header_html(*, llm_configured: bool, model: str | None) -> str:
    if llm_configured:
        status = f'<span class="status-pill live"><i></i>AI ranking · {_text(model)}</span>'
    else:
        status = '<span class="status-pill idle"><i></i>Rating fallback · no API key</span>'
    return compact(
        f"""
        <header class="bm-header">
          <div class="bm-brand">
            <span class="bm-logo">{_ICON_SPARK}</span>
            <div>
              <div class="bm-brand-name">BiteMind</div>
              <div class="bm-brand-tag">Find your next meal with AI</div>
            </div>
          </div>
          {status}
        </header>
        """
    )


def footer_html() -> str:
    return compact(
        """
        <footer class="bm-footer">
          <div>
            <div class="bm-brand-name small">BiteMind <span class="chip-ai">AI Concierge</span></div>
            <p class="quote">Filters narrow the table. The model explains the choice.</p>
          </div>
          <p class="fine">Data from the Zomato restaurant dataset on Hugging Face.
          Explanations are AI-generated and may be imperfect.</p>
        </footer>
        """
    )


def form_header_html() -> str:
    return compact(
        """
        <div class="panel-head">
          <div>
            <div class="panel-title">Taste Directives</div>
            <div class="panel-sub">Configure your dining preferences</div>
          </div>
          <span class="status-pill live small"><i></i>Ready</span>
        </div>
        """
    )


# ---------------------------------------------------------------------------
# Results components
# ---------------------------------------------------------------------------


def idle_html() -> str:
    return compact(
        """
        <div class="state-card idle">
          <div class="state-icon">✦</div>
          <h2>Awaiting your palate</h2>
          <p>Choose a location, budget, and rating floor, then add any notes about the
          mood you want. Your ranked shortlist will appear here.</p>
        </div>
        """
    )


def summary_html(summary: str) -> str:
    return compact(
        f"""
        <div class="synthesis">
          <div class="synthesis-icon">{_ICON_SPARK}</div>
          <div>
            <div class="label-caps accent">BiteMind Synthesis</div>
            <p class="editorial">“{_text(summary)}”</p>
          </div>
        </div>
        """
    )


def meta_bar_html(*, shown: int, filtered: int, sent_to_llm: int, fallback: bool) -> str:
    mode = (
        '<span class="pill warn">Rating fallback</span>'
        if fallback
        else '<span class="pill accent">AI ranked</span>'
    )
    return compact(
        f"""
        <div class="meta-bar">
          <div>
            <span class="meta-title">Curation Registry</span>
            <span class="meta-sub">Showing {shown} of {filtered} matches</span>
          </div>
          <div class="meta-pills">
            {mode}
            <span class="pill">Sent to LLM · {sent_to_llm}</span>
          </div>
        </div>
        """
    )


def _cuisine_chips(restaurant: Restaurant) -> str:
    if not restaurant.cuisine:
        return ""
    chips = "".join(f'<span class="chip">{escape(t.title())}</span>' for t in restaurant.cuisine)
    return f'<div class="chips">{chips}</div>'


def _cost_text(restaurant: Restaurant) -> str:
    cost = restaurant.cost
    if cost is None or cost == "":
        amount = ""
    elif isinstance(cost, (int, float)):
        amount = f"~₹{cost:g} for two"
    else:
        amount = escape(str(cost))
    band = _BUDGET_LABELS.get(restaurant.budget_band or "", "")
    if band and amount:
        return f'<span class="band">{band}</span> <span class="amount">({amount})</span>'
    if band:
        return f'<span class="band">{band}</span>'
    if amount:
        return f'<span class="amount">{amount}</span>'
    return '<span class="amount">Cost unavailable</span>'


def recommendation_card_html(item: Recommendation) -> str:
    restaurant = item.restaurant
    rating = "—" if restaurant.rating is None else f"{restaurant.rating:.1f}"
    explanation = _text((item.explanation or "").strip(), "No explanation available.")
    top = '<span class="rank-tag">Top match</span>' if item.rank == 1 else ""
    return compact(
        f"""
        <article class="rec-card">
          <div class="rank-col">
            <div class="rank-num">{item.rank}</div>
            {top}
          </div>
          <div class="rec-body">
            <h3 class="rec-name">{_text(restaurant.name)}</h3>
            <div class="rec-loc">{_ICON_PIN}<span>{_text(restaurant.location)}</span></div>
            {_cuisine_chips(restaurant)}
            <div class="rec-stats">
              <div class="rating">{_ICON_STAR}<strong>{rating}</strong></div>
              <span class="dot">•</span>
              <div class="cost">{_cost_text(restaurant)}</div>
            </div>
            <div class="why">
              <div class="label-caps accent">Why BiteMind recommends this</div>
              <p class="editorial">{explanation}</p>
            </div>
          </div>
        </article>
        """
    )


def notice_html(kind: str, title: str, body: str) -> str:
    """Callout with a left accent stripe. ``kind``: error | warn | info."""
    return compact(
        f"""
        <div class="notice {escape(kind)}">
          <div class="notice-title">{_text(title)}</div>
          <p>{_text(body)}</p>
        </div>
        """
    )


def empty_state_html(message: str, *, filtered: int, sent_to_llm: int) -> str:
    hints = ["Lower the minimum rating", "Set location to Any", "Set cuisine to Any", "Widen the budget"]
    chips = "".join(f'<span class="pill hint">{escape(h)}</span>' for h in hints)
    return compact(
        f"""
        <div class="state-card empty">
          <div class="state-icon">⌀</div>
          <div class="label-caps accent">0 direct matches</div>
          <h2>No restaurants matched these directives</h2>
          <p>{_text(message)}</p>
          <div class="label-caps muted">Try one of these relaxations</div>
          <div class="meta-pills center">{chips}</div>
          <div class="fine">Matched candidates: {filtered} · Sent to LLM: {sent_to_llm}</div>
        </div>
        """
    )


def skeleton_html(count: int = 3) -> str:
    card = (
        '<div class="rec-card skeleton"><div class="rank-col"><div class="sk sk-rank"></div></div>'
        '<div class="rec-body"><div class="sk sk-title"></div><div class="sk sk-line short"></div>'
        '<div class="sk sk-line"></div><div class="sk sk-block"></div></div></div>'
    )
    banner = (
        '<div class="synthesis"><div class="synthesis-icon">' + _ICON_SPARK + "</div><div>"
        '<div class="label-caps accent">BiteMind is thinking</div>'
        '<p class="editorial">Filtering the catalog and drafting personalised explanations…</p>'
        "</div></div>"
    )
    return banner + card * count
