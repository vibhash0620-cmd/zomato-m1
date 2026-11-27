# Architecture — AI-Powered Restaurant Recommendation System

## Overview

The system is a preference-driven recommendation app. Structured filters (location, budget, cuisine, rating) narrow the Zomato dataset to a candidate set; an LLM then ranks those candidates and writes short explanations. Deterministic filtering keeps results relevant and bounded; the LLM supplies ranking judgment and natural-language justification.

```text
┌─────────────┐    ┌──────────────────┐    ┌─────────────────┐    ┌──────────────┐
│  Presentation│───▶│  Preference API  │───▶│ Candidate Filter│───▶│ LLM Ranker   │
│  (UI / form) │◀───│  + orchestration │◀───│ (structured)    │◀───│ (rank+explain)│
└─────────────┘    └────────┬─────────┘    └────────┬────────┘    └──────┬───────┘
                            │                       │                    │
                            ▼                       ▼                    ▼
                   ┌────────────────┐      ┌────────────────┐   ┌────────────────┐
                   │ Preference     │      │ Restaurant     │   │ Prompt + LLM   │
                   │ model          │      │ store (cached  │   │ provider       │
                   └────────────────┘      │ HF dataset)    │   └────────────────┘
                                           └────────────────┘
```

## Design principles

| Principle | How it applies |
| --- | --- |
| Filter first, reason second | Never send the full dataset to the LLM; only a filtered candidate list |
| Structured + free-text | Location, budget, cuisine, and rating are hard filters; free-text preferences inform the LLM only |
| Explainability | Every recommendation includes an AI-written reason tied to the user’s preferences |
| Fail open on soft prefs | Missing or broad preferences widen the candidate set instead of blocking the request |
| Bounded LLM context | Cap candidates passed to the model (for example top N by rating/cost fit) to control cost and latency |

## Logical layers

### 1. Presentation layer

Collects user preferences and renders recommendations.

**Responsibilities**

- Form or chat-style input for location, budget, cuisine, minimum rating, and additional notes
- Validation and defaults (for example empty cuisine → no cuisine filter)
- Display of ranked results: name, cuisine, rating, estimated cost, explanation
- Loading and error states when the dataset or LLM call fails

**Suggested surface**

- Web UI (for example Streamlit, Gradio, or a lightweight React/FastAPI front end)
- Same backend contract whether the client is a form or an API consumer

### 2. Application / orchestration layer

Coordinates a single recommendation request end to end.

**Responsibilities**

- Accept a `UserPreferences` payload
- Invoke the data layer to load (or reuse) preprocessed restaurants
- Call the filter service with structured fields
- Truncate or prioritize candidates before prompting
- Build the LLM prompt and parse the model response into display DTOs
- Return a stable response shape to the presentation layer

**Primary use case**

```text
recommend(preferences) → RecommendationResult
```

### 3. Data ingestion and store

Owns loading and normalizing the Hugging Face Zomato dataset.

**Source**

[ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)

**Responsibilities**

- Download / load the dataset (once per process or from a local cache)
- Normalize fields used by filtering and display
- Map cost into budget bands (`low` / `medium` / `high`) when the source uses numeric or string cost
- Expose a queryable in-memory or file-backed restaurant collection

**Canonical restaurant record**

| Field | Role |
| --- | --- |
| `id` | Stable identifier within the session/cache |
| `name` | Display |
| `location` | Structured filter (city / area) |
| `cuisine` | Structured filter (may be multi-value) |
| `cost` | Raw cost for display and budget banding |
| `budget_band` | Derived: low / medium / high |
| `rating` | Structured filter (numeric) |
| `extra` | Optional attributes for LLM context (for example service notes) |

### 4. Candidate filter (integration layer)

Applies deterministic rules before any LLM call.

**Filter rules**

| Preference | Behavior |
| --- | --- |
| Location | Keep restaurants whose location matches (exact or normalized contains) |
| Budget | Keep restaurants whose `budget_band` matches, if provided |
| Cuisine | Keep restaurants that include the requested cuisine |
| Minimum rating | Keep restaurants with `rating >= minimum` |
| Additional preferences | Not used as hard filters; forwarded to the LLM |

**Post-filter steps**

- If the set is empty, relax the least critical constraint (for example cuisine) or return a clear “no match” response without calling the LLM
- If the set is large, select a top-K subset (for example by rating descending) to keep the prompt small
- Serialize candidates into a compact structure for the prompt (name, cuisine, rating, cost, location)

### 5. Recommendation engine (LLM)

Ranks filtered candidates and explains each pick.

**Responsibilities**

- Construct a system + user prompt that includes preferences and the candidate list
- Ask the model to return ranked items with short explanations (and optional summary)
- Parse structured output (JSON preferred) into `Recommendation` objects
- Fall back to a deterministic ranking (for example by rating) if the LLM fails, optionally without explanations

**Prompt contract (conceptual)**

```text
System: You rank restaurants for a user. Use only the provided candidates.
        Prefer matches to location, budget, cuisine, rating, and free-text notes.
        Return JSON: { "summary": "...", "items": [ { "id"|"name", "rank", "explanation" } ] }

User: Preferences: { location, budget, cuisine, min_rating, notes }
      Candidates: [ { id, name, location, cuisine, cost, rating }, ... ]
```

**LLM provider**

- Pluggable client (OpenAI-compatible API, or local model)
- Configuration via environment variables (API key, model name, temperature, max tokens)
- Temperature kept low for stable ranking

### 6. Output / response mapping

Maps LLM output back to UI fields.

**Per recommendation**

- Restaurant name
- Cuisine
- Rating
- Estimated cost
- AI-generated explanation
- Rank / order

**Aggregate**

- Optional one-line summary comparing the set
- Metadata: candidate count before/after filter, model used, whether fallback ranking was used

## Domain models

```text
UserPreferences
  location: string | null
  budget: "low" | "medium" | "high" | null
  cuisine: string | null
  min_rating: number | null
  additional_notes: string | null

Restaurant
  id: string
  name: string
  location: string
  cuisine: string | string[]
  cost: number | string
  budget_band: "low" | "medium" | "high"
  rating: number
  extra: map | null

Recommendation
  restaurant: Restaurant
  rank: number
  explanation: string

RecommendationResult
  summary: string | null
  items: Recommendation[]
  meta: { filtered_count, sent_to_llm, used_fallback }
```

## Request sequence

```text
User                UI                 Orchestrator          Filter           Store            LLM
 │                   │                      │                  │               │               │
 │── submit prefs ──▶│                      │                  │               │               │
 │                   │── recommend(prefs) ─▶│                  │               │               │
 │                   │                      │── get restaurants▶│               │               │
 │                   │                      │◀──── list ───────│◀── load/cache ─│               │
 │                   │                      │── apply(prefs) ─▶│               │               │
 │                   │                      │◀── candidates ───│               │               │
 │                   │                      │── top-K + prompt ────────────────────────────────▶│
 │                   │                      │◀── ranked JSON ──────────────────────────────────│
 │                   │◀── RecommendationResult                  │               │               │
 │◀── render cards ──│                      │                  │               │               │
```

## Suggested project structure

Greenfield layout aligned with the layers above:

```text
c:\Project\
├── docs\
│   ├── problemstatement.md
│   └── architecture.md
├── src\
│   ├── app.py                 # entry / UI wiring
│   ├── config.py              # env, model, top-K, cache paths
│   ├── models\                # UserPreferences, Restaurant, Recommendation DTOs
│   ├── data\
│   │   ├── loader.py          # Hugging Face load + preprocess + cache
│   │   └── schema.py          # field normalization / budget banding
│   ├── services\
│   │   ├── filter.py          # structured candidate filter
│   │   ├── prompt.py          # prompt templates
│   │   ├── llm.py             # provider client + parse/fallback
│   │   └── recommend.py       # orchestrator
│   └── ui\                    # form + results views (if split from app)
├── tests\
│   ├── test_filter.py
│   ├── test_loader.py
│   └── test_recommend.py
├── .env.example
├── requirements.txt
└── README.md
```

Exact framework choices (Streamlit vs FastAPI, which LLM SDK) can vary; the layer boundaries and contracts above stay the same.

## Configuration

| Setting | Purpose |
| --- | --- |
| Dataset id / local cache path | Avoid re-downloading on every run |
| `TOP_K_CANDIDATES` | Max restaurants sent to the LLM |
| `TOP_N_RESULTS` | How many recommendations to show |
| LLM API key, base URL, model | Provider wiring |
| Budget thresholds | Map numeric cost → low / medium / high |
| Default location / rating | Optional UX defaults |

## Cross-cutting concerns

### Caching

- Cache the preprocessed restaurant table on disk or in memory after first load
- Do not cache LLM answers keyed only by prefs unless product requirements ask for it (preferences + free text make keys noisy)

### Errors

| Failure | Behavior |
| --- | --- |
| Dataset load failure | Surface a clear error; do not call the LLM |
| Zero candidates after filter | Return empty result with a message; skip LLM |
| LLM timeout / invalid JSON | Fall back to rating-sorted top-N without explanations, or retry once |
| Partial prefs | Apply only the filters that are present |

### Security and privacy

- Keep API keys in environment variables, never in source
- Do not log full prompts if they might contain sensitive free-text notes in production deployments
- Treat the Hugging Face dataset as read-only third-party data

### Observability

- Log filter counts (input size → filtered size → sent to LLM)
- Log latency for load, filter, and LLM stages separately
- Record whether fallback ranking was used

## Technology options (non-binding)

| Concern | Reasonable choices |
| --- | --- |
| Language | Python (dataset + LLM ecosystem fit) |
| Dataset access | `datasets` (Hugging Face) |
| UI | Streamlit or Gradio for fastest demo; FastAPI + simple front end for API-first |
| LLM | Any chat-completions API with JSON-mode or constrained decoding |
| Tests | Pytest around filter rules and prompt/response parsing without live LLM calls |

## Architecture decision summary

1. **Two-stage pipeline** — structured filter then LLM rank/explain — is the core architecture, not a pure LLM-over-all-rows approach.
2. **Free-text preferences never hard-filter** the dataset; they only influence ranking and explanations.
3. **LLM output is structured** so the UI can render fixed fields (name, cuisine, rating, cost, explanation) reliably.
4. **Graceful degradation** keeps the product usable when the model is unavailable by falling back to deterministic ordering of filtered candidates.
