"""Streamlit UI — collect preferences and show restaurant recommendations."""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

# Allow `streamlit run src/app.py` from the project root.
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import streamlit as st

from src.config import settings
from src.data.loader import load_restaurants
from src.models.domain import Restaurant
from src.services.prompt import MAX_NOTES_CHARS
from src.services.recommend import recommend
from src.ui import components as c
from src.ui.catalog import cuisine_options, location_options
from src.ui.preferences import PreferenceFormData, parse_preferences
from src.ui.results import (
    render_idle,
    render_loading,
    render_results,
    render_system_error,
    render_validation_errors,
)
from src.ui.state import (
    KEY_BUDGET,
    KEY_CUISINE,
    KEY_LAST_RESULT,
    KEY_LOCATION,
    KEY_MIN_RATING,
    KEY_NOTES,
    KEY_RETRY,
    KEY_TOP_N,
    init_form_state,
    reset_filters,
)
from src.ui.theme import apply_theme

st.set_page_config(
    page_title="BiteMind — Restaurant Recommendations",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

_BUDGET_LABELS = {"Any": "Any", "low": "₹ Low", "medium": "₹₹ Med", "high": "₹₹₹ High"}


@st.cache_resource(show_spinner=False)
def _cached_restaurants() -> list[Restaurant]:
    return load_restaurants(settings)


def main() -> None:
    apply_theme()
    init_form_state()

    st.markdown(
        c.header_html(llm_configured=settings.llm_configured, model=settings.llm_model),
        unsafe_allow_html=True,
    )

    restaurants, load_error = _load_catalog()
    if load_error is not None:
        render_system_error(load_error, dataset=True)
        _footer()
        return

    assert restaurants is not None
    locations = location_options(restaurants)
    cuisines = cuisine_options(restaurants)

    left, right = st.columns([5, 7], gap="large")

    with left:
        submitted = _render_form(locations, cuisines)

    retry = st.session_state.pop(KEY_RETRY, False)

    with right:
        if submitted or retry:
            _run_recommendation()
        else:
            _render_cached_result()

    _footer()


def _render_form(locations: list[str], cuisines: list[str]) -> bool:
    with st.form("preferences_form", clear_on_submit=False):
        st.markdown(c.form_header_html(), unsafe_allow_html=True)
        st.selectbox(
            "Location",
            options=locations,
            key=KEY_LOCATION,
            help="Bangalore area from the catalog. Choose Any to skip.",
        )
        st.selectbox(
            "Cuisine",
            options=cuisines,
            key=KEY_CUISINE,
            help="Optional. Choose Any to skip the cuisine filter.",
        )
        st.radio(
            "Budget",
            options=list(_BUDGET_LABELS),
            format_func=_BUDGET_LABELS.__getitem__,
            horizontal=True,
            key=KEY_BUDGET,
            help="Mapped from approximate cost for two.",
        )
        st.slider(
            "Minimum rating",
            min_value=0.0,
            max_value=5.0,
            step=0.1,
            key=KEY_MIN_RATING,
            help="0.0 means no minimum. Only restaurants at or above this rating are kept.",
        )
        st.number_input(
            "How many recommendations?",
            min_value=1,
            max_value=20,
            step=1,
            key=KEY_TOP_N,
            help="Number of restaurants to show in the results.",
        )
        st.text_area(
            "Additional preferences (optional)",
            placeholder="e.g. family-friendly, quiet, outdoor seating",
            max_chars=MAX_NOTES_CHARS,
            key=KEY_NOTES,
            help=(
                "Optional free-text — influences ranking and explanations only, "
                "not hard filters."
            ),
            height=110,
        )
        submitted = st.form_submit_button("Get recommendations ✨", type="primary")
        st.form_submit_button("Reset filters", on_click=reset_filters)
    return submitted


def _run_recommendation() -> None:
    state = st.session_state
    parsed = parse_preferences(
        PreferenceFormData(
            location=state[KEY_LOCATION],
            budget=state[KEY_BUDGET],
            cuisine=state[KEY_CUISINE],
            min_rating=float(state[KEY_MIN_RATING]),
            top_n=int(state[KEY_TOP_N]),
            additional_notes=state[KEY_NOTES],
        )
    )
    if not parsed.ok:
        render_validation_errors(parsed.errors)
        return

    assert parsed.preferences is not None
    run_config = settings
    if parsed.top_n is not None:
        run_config = replace(settings, top_n_results=parsed.top_n)

    slot = st.empty()
    render_loading(slot)
    try:
        result = recommend(
            parsed.preferences,
            restaurants=_cached_restaurants(),
            config=run_config,
        )
    except Exception as exc:  # noqa: BLE001 — keep UI resilient
        slot.empty()
        state.pop(KEY_LAST_RESULT, None)
        render_system_error(exc)
        return

    state[KEY_LAST_RESULT] = result
    slot.empty()
    render_results(result)


def _load_catalog() -> tuple[list[Restaurant] | None, BaseException | None]:
    try:
        with st.spinner("Loading restaurant catalog…"):
            return _cached_restaurants(), None
    except Exception as exc:  # noqa: BLE001 — surface load failure in UI
        return None, exc


def _render_cached_result() -> None:
    result = st.session_state.get(KEY_LAST_RESULT)
    if result is None:
        render_idle()
    else:
        render_results(result)


def _footer() -> None:
    st.markdown(c.footer_html(), unsafe_allow_html=True)


main()
