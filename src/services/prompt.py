"""Prompt templates for Groq ranking + explanations."""

from __future__ import annotations

import json
from typing import Any

from src.models.domain import Restaurant, UserPreferences

# Free-text notes are truncated for the prompt (P09)
MAX_NOTES_CHARS = 500

SYSTEM_PROMPT = """You rank restaurants for a user. Use ONLY the provided candidates.
Do not invent restaurants, ratings, costs, or locations.
Prefer matches to location, budget, cuisine, rating, and free-text notes.
Return valid JSON only (no markdown fences) with this shape:
{
  "summary": "one short sentence comparing the set, or null",
  "items": [
    {"id": "<candidate id>", "rank": 1, "explanation": "short reason tied to preferences"}
  ]
}
Rank the best matches first. Include at most the number of items requested.
Every item must reference a candidate id from the list."""


def build_messages(
    preferences: UserPreferences,
    candidates: list[Restaurant],
    *,
    top_n: int,
) -> list[dict[str, str]]:
    """Build OpenAI-compatible chat messages (system + user)."""
    user_prompt = build_user_prompt(preferences, candidates, top_n=top_n)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


def build_user_prompt(
    preferences: UserPreferences,
    candidates: list[Restaurant],
    *,
    top_n: int,
) -> str:
    payload = {
        "preferences": _prefs_payload(preferences),
        "top_n": top_n,
        "candidates": [_candidate_payload(r) for r in candidates],
    }
    return (
        "Rank these restaurant candidates for the user preferences.\n"
        f"Return at most {top_n} items.\n"
        f"{json.dumps(payload, ensure_ascii=False)}"
    )


def _prefs_payload(preferences: UserPreferences) -> dict[str, Any]:
    notes = preferences.additional_notes
    if notes is not None:
        notes = notes.strip()
        if len(notes) > MAX_NOTES_CHARS:
            notes = notes[:MAX_NOTES_CHARS]
        if not notes:
            notes = None
    return {
        "location": preferences.location,
        "budget": preferences.budget,
        "cuisine": preferences.cuisine,
        "min_rating": preferences.min_rating,
        "additional_notes": notes,
    }


def _candidate_payload(restaurant: Restaurant) -> dict[str, Any]:
    return {
        "id": restaurant.id,
        "name": restaurant.name,
        "location": restaurant.location,
        "cuisine": list(restaurant.cuisine),
        "cost": restaurant.cost,
        "budget_band": restaurant.budget_band,
        "rating": restaurant.rating,
    }
