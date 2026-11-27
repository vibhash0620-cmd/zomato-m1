"""Streamlit presentation helpers."""

from src.ui.catalog import cuisine_options, location_options
from src.ui.preferences import PreferenceFormData, PreferenceParseResult, parse_preferences
from src.ui.results import (
    render_results,
    render_system_error,
    render_validation_errors,
)

__all__ = [
    "PreferenceFormData",
    "PreferenceParseResult",
    "cuisine_options",
    "location_options",
    "parse_preferences",
    "render_results",
    "render_system_error",
    "render_validation_errors",
]
