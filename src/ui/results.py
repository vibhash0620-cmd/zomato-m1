"""Render recommendation results, empty states, and errors in Streamlit."""

from __future__ import annotations

import streamlit as st

from src.models.domain import RecommendationResult
from src.ui import components as c
from src.ui.state import request_retry, reset_filters

_EMPTY_COPY = (
    "No restaurants matched those filters. Try a broader location, cuisine, "
    "budget, or lower minimum rating."
)
_LOAD_ERROR_COPY = (
    "Restaurant data could not be loaded. Check your network or cache, then try again."
)
_FALLBACK_BANNER = (
    "Showing top matches by rating. Personalized explanations are temporarily unavailable."
)
_GENERIC_ERROR_COPY = "Something went wrong while fetching recommendations. Please try again."


def _md(html: str) -> None:
    st.markdown(html, unsafe_allow_html=True)


def render_idle() -> None:
    _md(c.idle_html())


def render_loading(slot) -> None:
    """Show skeleton cards in ``slot`` (an ``st.empty()``/container)."""
    slot.markdown(c.skeleton_html(3), unsafe_allow_html=True)


def render_validation_errors(errors: list[str]) -> None:
    for message in errors:
        _md(c.notice_html("error", "Check your preferences", message))


def render_system_error(exc: BaseException | None = None, *, dataset: bool = False) -> None:
    message = _LOAD_ERROR_COPY if dataset else _GENERIC_ERROR_COPY
    _md(c.notice_html("error", "Recommendation engine temporarily unavailable", message))
    if exc is not None:
        st.caption(f"Details: {exc}")
    if not dataset:
        st.button("Retry", key="retry_btn", on_click=request_retry)


def render_results(result: RecommendationResult) -> None:
    """Show summary, meta, empty state, or recommendation cards."""
    if not result.items:
        _md(
            c.empty_state_html(
                result.summary or _EMPTY_COPY,
                filtered=result.meta.filtered_count,
                sent_to_llm=result.meta.sent_to_llm,
            )
        )
        st.button("Reset filters & broaden search", key="empty_reset", on_click=reset_filters)
        return

    if result.meta.used_fallback:
        _md(c.notice_html("warn", "Fallback mode", _FALLBACK_BANNER))

    if result.summary:
        _md(c.summary_html(result.summary))

    _md(
        c.meta_bar_html(
            shown=len(result.items),
            filtered=result.meta.filtered_count,
            sent_to_llm=result.meta.sent_to_llm,
            fallback=result.meta.used_fallback,
        )
    )

    for item in result.items:
        _md(c.recommendation_card_html(item))
