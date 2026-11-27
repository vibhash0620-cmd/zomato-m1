# Implementation Plan — AI-Powered Restaurant Recommendation System

Phase-wise plan to build the system described in [problemstatement.md](./problemstatement.md) and [architecture.md](./architecture.md). Each phase has a clear outcome, concrete tasks, and an exit check before moving on.

## Guiding approach

- Build the **filter-first, LLM-second** pipeline incrementally.
- Prefer a thin vertical slice early (data → filter → stub ranker → UI) so every later phase plugs into a working path.
- Keep domain models and service boundaries stable; swap stubs for real LLM and polish last.
- Default stack assumption (adjustable): **Python**, Hugging Face `datasets`, **Streamlit** (or Gradio) UI, OpenAI-compatible LLM client, **pytest**.

```text
Phase 0  Foundation
Phase 1  Data ingestion + models
Phase 2  Candidate filter
Phase 3  Orchestrator (deterministic path)
Phase 4  LLM rank + explain
Phase 5  UI + end-to-end demo
Phase 6  Hardening, tests, docs
```

---

## Phase 0 — Project foundation

**Goal:** Runnable repo skeleton, config, and dependency baseline.

### Tasks

- [x] Create the directory layout from architecture (`src/`, `tests/`, `docs/` already present)
- [x] Add `requirements.txt` (or `pyproject.toml`): `datasets`, UI framework, LLM SDK, `pytest`, `python-dotenv`
- [x] Add `.env.example` for dataset cache path, LLM key/base URL/model, `TOP_K_CANDIDATES`, `TOP_N_RESULTS`, budget thresholds
- [x] Add `src/config.py` that loads env with safe defaults
- [x] Add a minimal `README.md` (setup, run, required env vars)
- [x] Confirm local virtualenv installs cleanly

### Exit criteria

- `pip install -r requirements.txt` succeeds
- Config module imports without a real API key
- Repo layout matches architecture intent

---

## Phase 1 — Data ingestion and domain models

**Goal:** Load and normalize the Zomato Hugging Face dataset into a stable `Restaurant` list/cache.

### Tasks

- [x] Define dataclasses/Pydantic models: `UserPreferences`, `Restaurant`, `Recommendation`, `RecommendationResult`
- [x] Implement `src/data/loader.py` to load [ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)
- [x] Implement field extraction/normalization in `src/data/schema.py` (name, location, cuisine, cost, rating, optional extras)
- [x] Map cost → `budget_band` (`low` / `medium` / `high`) using configurable thresholds
- [x] Normalize cuisine (split multi-cuisine strings, case-fold for matching)
- [x] Add disk/memory cache so the dataset is not re-downloaded on every run
- [x] Unit-test normalization and budget banding on sample rows

### Exit criteria

- Loader returns a non-empty list of `Restaurant` with required fields populated
- Second load hits cache (no mandatory network after first success)
- Tests cover schema edge cases (missing rating, multi-cuisine, odd cost formats)

---

## Phase 2 — Structured candidate filter

**Goal:** Deterministic filtering from `UserPreferences` → candidate list, without any LLM.

### Tasks

- [x] Implement `src/services/filter.py` with rules for location, budget, cuisine, `min_rating`
- [x] Ensure free-text `additional_notes` are **not** used as hard filters
- [x] Support partial preferences (missing field = no constraint on that dimension)
- [x] Add top-K selection after filter (for example by rating descending) for later LLM bounding
- [x] Define empty-result behavior (clear empty list; optional single-constraint relaxation later)
- [x] Unit-test filter combinations and “no match” cases

### Exit criteria

- Given fixed fixtures, filter output is predictable and tested
- Partial prefs widen results as designed
- Top-K never exceeds configured `TOP_K_CANDIDATES`

---

## Phase 3 — Orchestrator with deterministic ranking

**Goal:** End-to-end `recommend(preferences)` that works **without** an LLM (rating-based fallback).

### Tasks

- [x] Implement `src/services/recommend.py` orchestrating: load → filter → top-K → rank → result DTO
- [x] Deterministic ranker: sort by rating (then cost/name as tie-breaker)
- [x] Populate `RecommendationResult.meta` (`filtered_count`, `sent_to_llm`, `used_fallback=true`)
- [x] Leave explanations empty or use a simple template (“Matches your filters…”) until Phase 4
- [x] Add an integration-style test with a tiny in-memory restaurant list (no Hugging Face required)
- [x] Configure Groq as the LLM provider (base URL / model defaults; used in Phase 4)

### Exit criteria

- Calling `recommend(...)` returns ordered recommendations from filtered data
- Pipeline runs offline with no API key
- Meta fields correctly reflect fallback mode

---

## Phase 4 — LLM ranking and explanations

**Goal:** Replace/augment deterministic ranking with LLM rank + explain; keep fallback.

### Tasks

- [x] Implement `src/services/prompt.py` (system + user prompt; candidates + preferences only)
- [x] Implement `src/services/llm.py` (provider client, JSON response parsing, retries)
- [x] Ask the model for structured JSON: summary + ranked items with `id`/`name`, `rank`, `explanation`
- [x] Map LLM output back onto `Restaurant` records; drop unknown IDs
- [x] On timeout/invalid JSON: retry once, then fall back to Phase 3 ranking
- [x] Cap candidates sent to the model; cap displayed `TOP_N_RESULTS`
- [x] Keep temperature low; make model/base URL configurable
- [x] Add tests with a mocked LLM client (valid JSON, malformed JSON, empty items)

### Exit criteria

- Happy path returns ranked items with non-empty explanations
- Failure path sets `used_fallback=true` and still returns useful results
- No full-dataset prompt; only filtered top-K leaves the process

---

## Phase 5 — Presentation UI and demo path

**Goal:** User-facing app that collects preferences and shows recommendations.

### Tasks

- [x] Build UI (`src/app.py` or `src/ui/`): inputs for location, budget, cuisine, min rating, additional notes
- [x] Validate/normalize form input into `UserPreferences`
- [x] Show loading state while recommend runs
- [x] Render result cards: name, cuisine, rating, estimated cost, explanation (+ optional summary)
- [x] Surface empty-filter and error messages clearly
- [x] Wire config so the app starts with `streamlit run` (or chosen equivalent)
- [x] Manual demo script: 2–3 preference combinations (narrow match, broad prefs, no match)

### Exit criteria

- A user can submit preferences and see ranked results in the browser
- Explanations appear when the LLM is configured; fallback still works without a key
- Empty and error states are understandable

---

## Phase 6 — Hardening, quality, and handoff

**Goal:** Production-minded polish for a portfolio/demo-ready repo.

### Tasks

- [ ] Expand tests: loader cache, filter matrix, orchestrator, LLM parse/fallback
- [ ] Log stage timings and filter counts (load / filter / LLM)
- [ ] Harden `.env.example` and README (setup, run, architecture link, known limits)
- [ ] Guard against logging API keys or overly verbose full prompts in default mode
- [ ] Optional: constraint-relaxation when filter returns zero (document behavior)
- [ ] Optional: simple API endpoint (FastAPI) reusing the same `recommend()` service
- [ ] Smoke-check on a clean machine / fresh venv

### Exit criteria

- Test suite passes without a live LLM (mocks only)
- README alone is enough to run the demo
- Docs (`problemstatement`, `architecture`, `implementation-plan`) stay consistent with the code

---

## Suggested sequencing and checkpoints

| Phase | Focus | Demo you can show |
| --- | --- | --- |
| 0 | Skeleton | Repo installs |
| 1 | Data | Print N normalized restaurants |
| 2 | Filter | CLI: prefs → candidate count + sample |
| 3 | Orchestrator | CLI: prefs → ranked list (no LLM) |
| 4 | LLM | CLI: prefs → ranked list + explanations |
| 5 | UI | Browser demo |
| 6 | Harden | Tests + README walkthrough |

Do not start Phase 4 until Phase 3’s offline path is stable. Do not polish UI heavily until the recommend service API is settled.

---

## Dependency map

```text
Phase 0 ──▶ Phase 1 ──▶ Phase 2 ──▶ Phase 3 ──▶ Phase 4 ──▶ Phase 5 ──▶ Phase 6
              │            │            │            │
              │            │            └────────────┴── UI can start thin in Phase 5
              │            └── tests grow with each service
              └── models used by all later phases
```

---

## Definition of done (project)

The project is done when:

1. The Hugging Face Zomato dataset loads and is cached/preprocessed.
2. Users can set location, budget, cuisine, minimum rating, and free-text notes.
3. Structured filters produce a bounded candidate set.
4. An LLM ranks candidates and explains each recommendation (with deterministic fallback).
5. The UI shows name, cuisine, rating, estimated cost, and explanation.
6. Core logic is covered by automated tests that do not require a live model call.

---

## Out of scope for this plan

- User accounts, history, or personalization beyond a single request
- Live Zomato/Google Maps APIs or booking flows
- Training or fine-tuning a custom ranking model
- Mobile apps or multi-tenant production deployment

These can be follow-on phases after the core demo above is complete.
