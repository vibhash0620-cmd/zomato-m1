"""Groq (OpenAI-compatible) ranking client: call, parse JSON, map to restaurants."""

from __future__ import annotations

import json
import logging
import re
import time
from dataclasses import dataclass
from typing import Any, Protocol

from src.config import Config, settings
from src.models.domain import Recommendation, Restaurant, UserPreferences
from src.services.prompt import build_messages

logger = logging.getLogger(__name__)

_FALLBACK_ITEM_EXPLANATION = "No explanation available."
_MAX_EXPLANATION_CHARS = 400
_JSON_FENCE = re.compile(r"```(?:json)?\s*([\s\S]*?)\s*```", re.IGNORECASE)


class ChatClient(Protocol):
    """Minimal chat-completions client (OpenAI / Groq compatible)."""

    def complete(
        self,
        *,
        messages: list[dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> str: ...


@dataclass(frozen=True)
class LLMRankOutcome:
    summary: str | None
    items: list[Recommendation]


class LLMError(RuntimeError):
    """Raised when the LLM call or parse fails after retries."""


class OpenAIChatClient:
    """Thin wrapper around the OpenAI SDK pointed at Groq."""

    def __init__(self, *, api_key: str, base_url: str) -> None:
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key, base_url=base_url)

    def complete(
        self,
        *,
        messages: list[dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        response = self._client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = response.choices[0].message.content
        if content is None or not str(content).strip():
            raise LLMError("Empty model response")
        return str(content)


def rank_with_llm(
    candidates: list[Restaurant],
    preferences: UserPreferences,
    *,
    config: Config | None = None,
    client: ChatClient | None = None,
    max_attempts: int = 2,
) -> LLMRankOutcome:
    """Ask Groq to rank candidates; raises LLMError on exhaustion of retries."""
    if not candidates:
        raise LLMError("No candidates to rank")

    cfg = config or settings
    chat = client or _default_client(cfg)
    messages = build_messages(preferences, candidates, top_n=cfg.top_n_results)

    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            raw = chat.complete(
                messages=messages,
                model=cfg.llm_model,
                temperature=cfg.llm_temperature,
                max_tokens=cfg.llm_max_tokens,
            )
            parsed = parse_rank_response(raw)
            items = map_llm_items_to_recommendations(
                parsed.get("items") or [],
                candidates,
                top_n=cfg.top_n_results,
            )
            if not items:
                raise LLMError("No valid items after mapping LLM output")
            summary = parsed.get("summary")
            if summary is not None:
                summary = str(summary).strip() or None
            return LLMRankOutcome(summary=summary, items=items)
        except Exception as exc:  # retry once on timeout / bad JSON / empty (L01, L04)
            last_error = exc
            logger.warning(
                "LLM rank attempt %s/%s failed: %s",
                attempt,
                max_attempts,
                _safe_error(exc),
            )
            if attempt < max_attempts:
                time.sleep(0.4 * attempt)

    raise LLMError(f"LLM ranking failed after {max_attempts} attempts: {_safe_error(last_error)}")


def parse_rank_response(raw: str) -> dict[str, Any]:
    """Parse model text into a dict; strips markdown fences if present (L04)."""
    text = (raw or "").strip()
    if not text:
        raise LLMError("Empty response to parse")

    fence = _JSON_FENCE.search(text)
    if fence:
        text = fence.group(1).strip()
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise LLMError("Response is not JSON object")
        text = text[start : end + 1]

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LLMError(f"Malformed JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise LLMError("JSON root must be an object")
    if "items" not in data:
        raise LLMError("JSON missing 'items'")
    if not isinstance(data["items"], list):
        raise LLMError("'items' must be a list")
    return data


def map_llm_items_to_recommendations(
    items: list[Any],
    candidates: list[Restaurant],
    *,
    top_n: int,
) -> list[Recommendation]:
    """Map LLM items onto Restaurant records; drop unknowns; cap at top_n (L07, L09)."""
    by_id = {r.id: r for r in candidates}
    by_name = {_norm_name(r.name): r for r in candidates}
    seen_ids: set[str] = set()
    mapped: list[Recommendation] = []

    # Prefer model rank when present, else preserve response order (L08)
    def sort_key(entry: tuple[int, Any]) -> tuple[int, int]:
        index, item = entry
        if isinstance(item, dict) and isinstance(item.get("rank"), (int, float)):
            return (0, int(item["rank"]))
        return (1, index)

    ordered = [item for _, item in sorted(enumerate(items), key=sort_key)]

    for item in ordered:
        if len(mapped) >= max(0, top_n):
            break
        if not isinstance(item, dict):
            continue

        restaurant = _resolve_restaurant(item, by_id=by_id, by_name=by_name)
        if restaurant is None or restaurant.id in seen_ids:
            continue

        explanation = item.get("explanation")
        if explanation is None or not str(explanation).strip():
            explanation = _FALLBACK_ITEM_EXPLANATION
        else:
            explanation = str(explanation).strip()
            if len(explanation) > _MAX_EXPLANATION_CHARS:
                explanation = explanation[:_MAX_EXPLANATION_CHARS].rstrip() + "…"

        seen_ids.add(restaurant.id)
        mapped.append(
            Recommendation(
                restaurant=restaurant,
                rank=len(mapped) + 1,
                explanation=explanation,
            )
        )

    return mapped


def _resolve_restaurant(
    item: dict[str, Any],
    *,
    by_id: dict[str, Restaurant],
    by_name: dict[str, Restaurant],
) -> Restaurant | None:
    raw_id = item.get("id")
    if raw_id is not None and str(raw_id) in by_id:
        return by_id[str(raw_id)]

    raw_name = item.get("name")
    if raw_name is not None:
        return by_name.get(_norm_name(str(raw_name)))
    return None


def _norm_name(name: str) -> str:
    return name.strip().casefold()


def _default_client(cfg: Config) -> ChatClient:
    if not cfg.llm_api_key:
        raise LLMError("LLM API key is not configured")
    return OpenAIChatClient(api_key=cfg.llm_api_key, base_url=cfg.llm_base_url)


def _safe_error(exc: Exception | None) -> str:
    """Stringify errors without leaking secrets."""
    if exc is None:
        return "unknown error"
    text = str(exc)
    # Avoid echoing long provider payloads in logs
    return text[:300]
