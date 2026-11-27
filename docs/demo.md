# Manual demo script — Phase 5 UI

Run the app from the project root (venv activated, `.env` configured):

```bash
streamlit run src/app.py
```

Use these preference combinations to exercise the happy path, broad prefs, and empty filter.

---

## 1. Narrow match (expect ranked cards)

| Field | Value |
| --- | --- |
| Location | `Koramangala` (dropdown) |
| Cuisine | `Chinese` (optional dropdown) |
| Budget | `medium` |
| Minimum rating | `4.0` |
| Additional notes | `Good for a quick dinner` |

**Expect:** Several restaurants with location/cuisine/rating fit. With `GROQ_API_KEY` set, explanations should be preference-aware; without a key, rating fallback banner and template explanations.

---

## 2. Broad preferences (expect many candidates, top-N shown)

| Field | Value |
| --- | --- |
| Location | `Any` |
| Cuisine | `Cafe` (or `Any`) |
| Budget | `Any` |
| Minimum rating | `Any` |
| Additional notes | `Quiet spot with wifi` |

**Expect:** Non-empty results (cuisine-only filter). Header pill shows AI ranking or rating fallback mode. The Curation Registry bar shows filtered count ≥ results shown.

---

## 3. No match (expect empty state)

| Field | Value |
| --- | --- |
| Location | `Koramangala` |
| Cuisine | pick a rare/odd cuisine if listed, or pair tight constraints |
| Budget | `low` |
| Minimum rating | `4.8` |
| Additional notes | *(blank)* |

**Expect:** Info message suggesting broader filters. No fake restaurant cards. `Sent to LLM: 0`.

---

## Quick checks

- [ ] Submit while data loads shows a spinner (first run may take longer for cache warm-up).
- [ ] Invalid paths are covered by the Budget dropdown (no free-text budget).
- [ ] After a successful run, changing fields and submitting again replaces the previous result set.
- [ ] Refreshing the browser clears session results; next submit starts clean.
