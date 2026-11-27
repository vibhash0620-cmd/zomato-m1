"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

_PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Groq OpenAI-compatible defaults (Phase 4 will call this endpoint)
_DEFAULT_LLM_BASE_URL = "https://api.groq.com/openai/v1"
_DEFAULT_LLM_MODEL = "openai/gpt-oss-20b"


def _env(key: str, default: str | None = None) -> str | None:
    value = os.getenv(key)
    if value is None or value.strip() == "":
        return default
    return value.strip()


def _env_int(key: str, default: int) -> int:
    raw = _env(key)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_float(key: str, default: float) -> float:
    raw = _env(key)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class Config:
    """Runtime settings with safe defaults (no API key required to import)."""

    hf_dataset_id: str
    dataset_cache_dir: Path
    llm_api_key: str | None
    llm_base_url: str
    llm_model: str
    llm_temperature: float
    llm_max_tokens: int
    top_k_candidates: int
    top_n_results: int
    budget_low_max: int
    budget_medium_max: int

    @property
    def llm_configured(self) -> bool:
        return bool(self.llm_api_key)


def load_config() -> Config:
    """Build config from env; missing LLM key is allowed (fallback path)."""
    cache_raw = _env("DATASET_CACHE_DIR", ".cache/restaurants") or ".cache/restaurants"
    cache_path = Path(cache_raw)
    if not cache_path.is_absolute():
        cache_path = _PROJECT_ROOT / cache_path

    # Prefer LLM_API_KEY; accept GROQ_API_KEY as a convenient alias
    llm_api_key = _env("LLM_API_KEY") or _env("GROQ_API_KEY")

    return Config(
        hf_dataset_id=_env(
            "HF_DATASET_ID",
            "ManikaSaini/zomato-restaurant-recommendation",
        )
        or "ManikaSaini/zomato-restaurant-recommendation",
        dataset_cache_dir=cache_path,
        llm_api_key=llm_api_key,
        llm_base_url=_env("LLM_BASE_URL", _DEFAULT_LLM_BASE_URL)
        or _DEFAULT_LLM_BASE_URL,
        llm_model=_env("LLM_MODEL", _DEFAULT_LLM_MODEL) or _DEFAULT_LLM_MODEL,
        llm_temperature=_env_float("LLM_TEMPERATURE", 0.2),
        llm_max_tokens=_env_int("LLM_MAX_TOKENS", 1024),
        top_k_candidates=max(0, _env_int("TOP_K_CANDIDATES", 20)),
        top_n_results=max(0, _env_int("TOP_N_RESULTS", 5)),
        budget_low_max=_env_int("BUDGET_LOW_MAX", 300),
        budget_medium_max=_env_int("BUDGET_MEDIUM_MAX", 700),
    )


# Module-level singleton for convenient imports
settings = load_config()
