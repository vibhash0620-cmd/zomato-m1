"""Recommendation orchestrator: load → filter → top-K → LLM rank (or fallback)."""

from __future__ import annotations

import logging

from src.config import Config, settings
from src.data.loader import load_restaurants
from src.models.domain import (
    Recommendation,
    RecommendationMeta,
    RecommendationResult,
    Restaurant,
    UserPreferences,
)
from src.services.filter import apply_filters, select_top_k
from src.services.llm import ChatClient, LLMError, rank_with_llm

logger = logging.getLogger(__name__)

_FALLBACK_EXPLANATION = "Matches your filters; ranked by rating."
_FALLBACK_SUMMARY = "Top matches ranked by rating."
_EMPTY_SUMMARY = "No restaurants matched those filters."


def recommend(
    preferences: UserPreferences,
    *,
    restaurants: list[Restaurant] | None = None,
    config: Config | None = None,
    llm_client: ChatClient | None = None,
) -> RecommendationResult:
    """End-to-end recommend path.

    Uses Groq when an API key is configured; on LLM failure falls back to
    deterministic rating ranking (Phase 3 path).
    """
    cfg = config or settings
    catalog = restaurants if restaurants is not None else load_restaurants(cfg)

    filtered = apply_filters(catalog, preferences)
    filtered_count = len(filtered)

    if filtered_count == 0:
        return RecommendationResult(
            summary=_EMPTY_SUMMARY,
            items=[],
            meta=RecommendationMeta(
                filtered_count=0,
                sent_to_llm=0,
                used_fallback=True,
            ),
        )

    candidates = select_top_k(filtered, cfg.top_k_candidates)

    if cfg.llm_configured or llm_client is not None:
        sent_to_llm = len(candidates)
        try:
            outcome = rank_with_llm(
                candidates,
                preferences,
                config=cfg,
                client=llm_client,
            )
            return RecommendationResult(
                summary=outcome.summary,
                items=outcome.items,
                meta=RecommendationMeta(
                    filtered_count=filtered_count,
                    sent_to_llm=sent_to_llm,
                    used_fallback=False,
                ),
            )
        except LLMError as exc:
            logger.warning("LLM path failed; using deterministic fallback: %s", exc)
            ranked = _deterministic_rank(candidates, top_n=cfg.top_n_results)
            return RecommendationResult(
                summary=_FALLBACK_SUMMARY,
                items=ranked,
                meta=RecommendationMeta(
                    filtered_count=filtered_count,
                    sent_to_llm=sent_to_llm,
                    used_fallback=True,
                ),
            )

    ranked = _deterministic_rank(candidates, top_n=cfg.top_n_results)
    return RecommendationResult(
        summary=_FALLBACK_SUMMARY,
        items=ranked,
        meta=RecommendationMeta(
            filtered_count=filtered_count,
            sent_to_llm=0,
            used_fallback=True,
        ),
    )


def _deterministic_rank(
    candidates: list[Restaurant],
    *,
    top_n: int,
) -> list[Recommendation]:
    """Rating-sorted recommendations with template explanations (R04)."""
    if top_n <= 0:
        return []

    ordered = select_top_k(candidates, min(top_n, len(candidates)))
    return [
        Recommendation(
            restaurant=restaurant,
            rank=index,
            explanation=_FALLBACK_EXPLANATION,
        )
        for index, restaurant in enumerate(ordered, start=1)
    ]
