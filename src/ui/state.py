"""Session-state keys, defaults, and callbacks for the preference form."""

from __future__ import annotations

import streamlit as st

from src.config import settings

KEY_LOCATION = "pref_location"
KEY_BUDGET = "pref_budget"
KEY_CUISINE = "pref_cuisine"
KEY_MIN_RATING = "pref_min_rating"
KEY_TOP_N = "pref_top_n"
KEY_NOTES = "pref_notes"
KEY_LAST_RESULT = "last_result"
KEY_RETRY = "_retry_request"

DEFAULT_MIN_RATING = 4.0


def default_top_n() -> int:
    return max(1, min(settings.top_n_results or 5, 20))


def init_form_state() -> None:
    """Seed widget state once so widgets don't need ``index``/``value`` args."""
    st.session_state.setdefault(KEY_LOCATION, "Any")
    st.session_state.setdefault(KEY_BUDGET, "Any")
    st.session_state.setdefault(KEY_CUISINE, "Any")
    st.session_state.setdefault(KEY_MIN_RATING, DEFAULT_MIN_RATING)
    st.session_state.setdefault(KEY_TOP_N, default_top_n())
    st.session_state.setdefault(KEY_NOTES, "")


def reset_filters() -> None:
    """Button callback: restore defaults and clear any previous result."""
    st.session_state[KEY_LOCATION] = "Any"
    st.session_state[KEY_BUDGET] = "Any"
    st.session_state[KEY_CUISINE] = "Any"
    st.session_state[KEY_MIN_RATING] = DEFAULT_MIN_RATING
    st.session_state[KEY_TOP_N] = default_top_n()
    st.session_state[KEY_NOTES] = ""
    st.session_state.pop(KEY_LAST_RESULT, None)


def request_retry() -> None:
    """Button callback: re-run the last form values on the next script run."""
    st.session_state[KEY_RETRY] = True
