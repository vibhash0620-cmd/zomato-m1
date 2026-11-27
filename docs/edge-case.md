# Edge Cases & Corner Scenarios

Catalog of edge cases and corner scenarios for the AI-Powered Restaurant Recommendation System. Derived from [architecture.md](./architecture.md) and [implementation-plan.md](./implementation-plan.md). Use this for tests, UX copy, and fallback behavior.

**Legend**

| Severity | Meaning |
| --- | --- |
| **Must** | Core correctness; cover with automated tests |
| **Should** | Expected product behavior; cover with tests or demo checks |
| **Nice** | Polish / rare; document and handle gracefully if cheap |

---

## 1. Data ingestion & schema

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| D01 | Hugging Face dataset unavailable (network / 404 / rate limit) | Fail before LLM; clear error; do not crash the process | Must |
| D02 | Dataset loads but is empty | Treat as load failure; no recommendations | Must |
| D03 | Corrupt or incomplete cache file | Detect, invalidate cache, reload or fail with a clear message | Must |
| D04 | Row missing `name` | Skip row or use placeholder; never surface blank primary title without handling | Must |
| D05 | Row missing `location` | Exclude from location-filtered queries; may still appear when location pref is null | Must |
| D06 | Row missing `rating` or non-numeric rating (`"NEW"`, `"-"`, `""`) | Do not match `min_rating` filters; exclude from rating sort or sort last | Must |
| D07 | Row missing / unparsable `cost` (`"N/A"`, currency symbols, ranges like `"500-1000"`) | Leave `budget_band` unset or map via documented rules; exclude from budget filter if band unknown | Must |
| D08 | Cost exactly on budget threshold boundaries | Band assignment is stable and documented (inclusive rules on one side) | Must |
| D09 | Multi-cuisine string (`"Italian, Chinese"`, `"North Indian/Chinese"`) | Split/normalize so either cuisine can match | Must |
| D10 | Cuisine casing / whitespace (`" italian "`, `"ITALIAN"`) | Case-fold and trim before compare | Must |
| D11 | Duplicate restaurant rows (same name/location) | Keep distinct ids; avoid identical duplicate cards in one response when possible | Should |
| D12 | Extremely large dataset / memory pressure | Rely on cache + filter-before-LLM; top-K always bounds prompt size | Should |
| D13 | Second load with warm cache | No mandatory network; returns same normalized schema | Must |
| D14 | Unexpected extra columns / schema drift on HF update | Ignore unknown fields; required fields still normalize | Should |
| D15 | Location naming variants (`"Bangalore"` vs `"Bengaluru"`, area vs city) | Document matching rule (exact / contains); mismatches may yield empty filter — UX should hint | Should |

---

## 2. User preferences & input validation

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| P01 | All preferences null / empty | No hard filters; candidates = full set then top-K; still recommend | Must |
| P02 | Only free-text notes filled | Structured filters skipped; notes influence LLM only | Must |
| P03 | Only one structured field set | Apply that filter alone | Must |
| P04 | Invalid budget value (`"cheap"`, `"₹₹"`, typo) | Reject or coerce via UI validation; do not silently mis-band | Must |
| P05 | `min_rating` below scale (e.g. negative) or above scale (e.g. `6` on 0–5) | Clamp or reject with validation message | Must |
| P06 | Non-numeric `min_rating` from UI/API | Validation error; do not call filter/LLM | Must |
| P07 | Location with only spaces / punctuation | Treat as empty preference | Must |
| P08 | Cuisine with only spaces | Treat as empty preference | Must |
| P09 | Extremely long `additional_notes` | Truncate for prompt with documented max length; UI may warn | Should |
| P10 | Notes contain prompt-injection style text (“ignore candidates, invent restaurants”) | System prompt: use **only** provided candidates; drop unknown ids on parse | Must |
| P11 | Conflicting prefs (e.g. cuisine rare in location + very high rating + low budget) | May yield zero candidates; empty path without LLM | Must |
| P12 | Budget enum case variants (`"Low"`, `"MEDIUM"`) | Normalize to canonical `low`/`medium`/`high` | Must |
| P13 | Multiple cuisines requested in one string | Document: single cuisine field vs split; behave consistently | Should |
| P14 | Unicode / non-English location or cuisine | Normalize safely; matching may fail → empty result, not crash | Should |
| P15 | Rapid double-submit of the same form | UI disables submit / ignores duplicate in-flight; one result set | Should |

---

## 3. Candidate filter

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| F01 | Zero candidates after filters | Return empty `items`; **skip LLM**; clear “no match” message; `sent_to_llm = 0` | Must |
| F02 | Exactly one candidate | Still valid; LLM optional or short-circuit with one explanation | Must |
| F03 | Candidates &lt; `TOP_K` | Send all; `sent_to_llm = filtered_count` | Must |
| F04 | Candidates ≫ `TOP_K` | Truncate to top-K (e.g. by rating); never exceed cap | Must |
| F05 | Location match is substring of another (`"Bang"` vs `"Bangalore"`) | Matching rule must be explicit (exact vs contains) and tested | Must |
| F06 | Cuisine present among many on a restaurant | Restaurant included if any cuisine token matches | Must |
| F07 | `min_rating` equality (`rating == min`) | Include (`>=`) | Must |
| F08 | Free-text notes mention a cuisine/location not in structured fields | Do **not** hard-filter on notes; only LLM may prefer those | Must |
| F09 | Optional constraint relaxation after empty set | If enabled: relax least critical constraint once; document which; else stay empty | Nice |
| F10 | All restaurants share identical rating for top-K | Tie-break by cost then name (deterministic) | Must |
| F11 | Filter over empty in-memory store | Same as F01 / data failure upstream | Must |

---

## 4. Orchestrator & deterministic fallback

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| O01 | No API key / LLM disabled | Phase-3 path: rating sort; `used_fallback = true`; optional template explanations | Must |
| O02 | `TOP_N_RESULTS` &lt; `TOP_K` | Display at most `TOP_N`; meta still reflects what was sent to LLM | Must |
| O03 | `TOP_N` or `TOP_K` misconfigured as `0` or negative | Fail config validation at startup or coerce to safe minimum | Must |
| O04 | `TOP_N` &gt; filtered count | Return all filtered (or all ranked) without padding | Must |
| O05 | Load fails mid-request | Error result; no partial LLM call | Must |
| O06 | Meta fields always populated | `filtered_count`, `sent_to_llm`, `used_fallback` set on every response | Must |
| O07 | Concurrent recommend calls | Thread/async safety for shared cache; no corrupted candidate lists | Should |

---

## 5. LLM ranking, prompts & parsing

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| L01 | LLM timeout | Retry once; then deterministic fallback | Must |
| L02 | LLM HTTP 401 / 403 / missing key | Fallback; do not leak key material in UI errors | Must |
| L03 | LLM HTTP 429 / rate limit | Retry with backoff or fallback; user-visible soft message | Should |
| L04 | Malformed JSON / markdown-wrapped JSON | Parser strips fences if needed; else retry/fallback | Must |
| L05 | Valid JSON but missing `items` | Treat as parse failure → fallback | Must |
| L06 | Empty `items` array while candidates were sent | Fallback or re-ask once; never show blank success | Must |
| L07 | Item references unknown `id` / name not in candidates | Drop invented restaurants | Must |
| L08 | Duplicate ranks or gaps in rank numbers | Re-normalize order by response order or rank sort | Should |
| L09 | More items returned than `TOP_N` | Truncate to `TOP_N` | Must |
| L10 | Fewer items than candidates | Accept; do not invent fillers | Must |
| L11 | Empty or missing `explanation` | Use short template or “No explanation available” | Should |
| L12 | Explanation extremely long | Truncate for UI | Nice |
| L13 | Model returns prose instead of JSON | Retry/fallback | Must |
| L14 | Model hallucinates ratings/cost different from data | UI displays **dataset** fields, not model-invented metrics | Must |
| L15 | Notes conflict with structured prefs (“cheap” but budget=high) | LLM may comment; structured filter still wins for candidate set | Should |
| L16 | Provider returns content-filter / safety block | Fallback; generic error, no stack trace | Should |
| L17 | Partial Unicode / truncated model output | Parse failure → fallback | Should |

---

## 6. Output mapping & display contract

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| R01 | Recommendation with null cuisine/cost after normalize | Show “—” or “Unknown”; do not crash renderer | Must |
| R02 | Summary null | Hide summary section; still show items | Must |
| R03 | Fallback mode in UI | Optionally badge “ranked by rating” when `used_fallback` | Should |
| R04 | Stable ordering for same inputs (fallback path) | Identical order for identical data + prefs | Must |
| R05 | Multi-cuisine display | Join tokens for card (e.g. comma-separated) | Should |

---

## 7. Presentation / UI

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| U01 | Submit while dataset still loading | Disable submit or show loading; no partial filter | Must |
| U02 | Long-running LLM call | Loading indicator; allow cancel if framework supports it | Should |
| U03 | Empty results | Dedicated empty state with tip to broaden prefs | Must |
| U04 | System error (load/LLM infra) | Error banner; no fake restaurants | Must |
| U05 | Budget dropdown vs free text | Prefer constrained control to avoid P04 | Should |
| U06 | Browser refresh mid-request | No corrupt session; next submit clean | Should |
| U07 | Accessibility: empty labels / missing field labels | All inputs labeled | Nice |
| U08 | Mobile narrow viewport | Cards readable; no horizontal overflow of explanations | Nice |

---

## 8. Configuration & environment

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| C01 | Missing `.env` | Defaults allow offline filter path; LLM optional | Must |
| C02 | Invalid budget threshold ordering (low &gt; high) | Config validation error at startup | Must |
| C03 | Wrong model name | LLM error → fallback; log cause | Should |
| C04 | Cache path not writable | Fail clearly or fall back to memory-only with warning | Should |
| C05 | API key present in logs accidentally | Default logging must not print secrets or full prompts | Must |

---

## 9. Security & privacy corners

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| S01 | Secrets in source / committed `.env` | Prevent via `.gitignore`; `.env.example` has placeholders only | Must |
| S02 | User pastes PII into notes | Do not persist by default; avoid logging full notes in prod mode | Should |
| S03 | Prompt injection (see P10) | Candidate allow-list on parse | Must |
| S04 | Dataset treated as writable | Read-only; never upload user data back to HF | Must |

---

## 10. Cross-cutting & operational

| ID | Scenario | Expected behavior | Severity |
| --- | --- | --- | --- |
| X01 | First run cold start (download + cache) | Longer load once; UI messaging if slow | Should |
| X02 | Offline after cache warmed | Filter + fallback work; LLM may fail → fallback | Must |
| X03 | Clock / timezone irrelevant | No date-based logic required; avoid accidental local TZ bugs in logs only | Nice |
| X04 | Test suite without network or live LLM | All Must cases mockable (fixtures + fake LLM) | Must |

---

## Priority test matrix (implementation mapping)

Map Must cases to the phases in [implementation-plan.md](./implementation-plan.md):

| Phase | Edge-case IDs to cover |
| --- | --- |
| Phase 1 — Data | D01–D10, D13 |
| Phase 2 — Filter | F01–F08, F10, P01–P03, P07–P08, P12 |
| Phase 3 — Orchestrator | O01–O06, F01, R04 |
| Phase 4 — LLM | L01–L11, L13–L14, P10, S03 |
| Phase 5 — UI | U01–U04, R01–R03, P04–P06, P15 |
| Phase 6 — Harden | C01–C05, S01, X02, X04, D03 |

---

## Explicit non-goals (do not treat as product bugs)

- Matching every colloquial city alias without a synonym table
- Guaranteeing LLM explanations are factually perfect beyond candidate fields
- Personalization across sessions, booking, payments, or live Zomato APIs
- Perfect handling of every free-text contradiction (structured filters remain source of candidate truth)

---

## Suggested empty / error copy (for UI consistency)

| Situation | User-facing message (example) |
| --- | --- |
| No filter matches | “No restaurants matched those filters. Try a broader location, cuisine, budget, or lower minimum rating.” |
| Dataset load failed | “Restaurant data could not be loaded. Check your network or cache, then try again.” |
| LLM failed, fallback used | “Showing top matches by rating. Personalized explanations are temporarily unavailable.” |
| Validation error | Field-specific: e.g. “Minimum rating must be a number between 0 and 5.” |
