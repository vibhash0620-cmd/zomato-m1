"""Load and cache normalized restaurants from the Hugging Face Zomato dataset."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from src.config import Config, settings
from src.data.schema import row_to_restaurant
from src.models.domain import Restaurant

logger = logging.getLogger(__name__)

_CACHE_FILENAME = "restaurants.json"
_MEMORY_CACHE: list[Restaurant] | None = None


class DatasetLoadError(RuntimeError):
    """Raised when the dataset cannot be loaded or is empty (D01, D02)."""


def load_restaurants(
    config: Config | None = None,
    *,
    force_reload: bool = False,
    use_memory_cache: bool = True,
) -> list[Restaurant]:
    """Return normalized restaurants, preferring memory then disk cache (D13).

    On cold start: download from Hugging Face, normalize, write disk cache.
    """
    global _MEMORY_CACHE
    cfg = config or settings

    if use_memory_cache and not force_reload and _MEMORY_CACHE is not None:
        return list(_MEMORY_CACHE)

    cache_path = _cache_file(cfg)
    if not force_reload and cache_path.is_file():
        try:
            restaurants = _read_disk_cache(cache_path)
            if not restaurants:
                raise DatasetLoadError("Cached restaurant list is empty")
            if use_memory_cache:
                _MEMORY_CACHE = restaurants
            logger.info("Loaded %s restaurants from disk cache", len(restaurants))
            return list(restaurants)
        except DatasetLoadError:
            raise
        except Exception as exc:  # corrupt cache → invalidate and reload (D03)
            logger.warning("Invalid cache at %s (%s); reloading", cache_path, exc)
            try:
                cache_path.unlink(missing_ok=True)
            except OSError:
                pass

    restaurants = _load_from_huggingface(cfg)
    if not restaurants:
        raise DatasetLoadError("Dataset loaded but contained no usable restaurants")

    try:
        _write_disk_cache(cache_path, restaurants)
    except OSError as exc:
        logger.warning("Could not write restaurant cache to %s: %s", cache_path, exc)

    if use_memory_cache:
        _MEMORY_CACHE = restaurants
    logger.info("Loaded %s restaurants from Hugging Face", len(restaurants))
    return list(restaurants)


def clear_memory_cache() -> None:
    """Drop the in-process cache (useful in tests)."""
    global _MEMORY_CACHE
    _MEMORY_CACHE = None


def _cache_file(cfg: Config) -> Path:
    return cfg.dataset_cache_dir / _CACHE_FILENAME


def _load_from_huggingface(cfg: Config) -> list[Restaurant]:
    try:
        from datasets import load_dataset
    except ImportError as exc:
        raise DatasetLoadError(
            "The 'datasets' package is required to load restaurant data"
        ) from exc

    try:
        dataset = load_dataset(cfg.hf_dataset_id, split="train")
    except Exception as exc:
        raise DatasetLoadError(
            f"Failed to load Hugging Face dataset '{cfg.hf_dataset_id}': {exc}"
        ) from exc

    restaurants: list[Restaurant] = []
    for index, row in enumerate(dataset):
        restaurant = row_to_restaurant(
            row,
            index=index,
            low_max=cfg.budget_low_max,
            medium_max=cfg.budget_medium_max,
        )
        if restaurant is not None:
            restaurants.append(restaurant)
    return restaurants


def _restaurant_to_dict(restaurant: Restaurant) -> dict[str, Any]:
    return {
        "id": restaurant.id,
        "name": restaurant.name,
        "location": restaurant.location,
        "cuisine": list(restaurant.cuisine),
        "cost": restaurant.cost,
        "budget_band": restaurant.budget_band,
        "rating": restaurant.rating,
        "extra": restaurant.extra,
    }


def _dict_to_restaurant(data: dict[str, Any]) -> Restaurant:
    return Restaurant(
        id=str(data["id"]),
        name=str(data["name"]),
        location=str(data.get("location") or ""),
        cuisine=list(data.get("cuisine") or []),
        cost=data.get("cost"),
        budget_band=data.get("budget_band"),
        rating=data.get("rating"),
        extra=data.get("extra"),
    )


def _write_disk_cache(path: Path, restaurants: list[Restaurant]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "count": len(restaurants),
        "items": [_restaurant_to_dict(r) for r in restaurants],
    }
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    tmp.replace(path)


def _read_disk_cache(path: Path) -> list[Restaurant]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or "items" not in raw:
        raise ValueError("Cache missing 'items' list")
    items = raw["items"]
    if not isinstance(items, list):
        raise ValueError("Cache 'items' is not a list")
    return [_dict_to_restaurant(item) for item in items]
