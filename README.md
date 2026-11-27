# AI-Powered Restaurant Recommendation System

Filter-first, LLM-second recommendations over the Zomato Hugging Face dataset. Structured preferences (location, budget, cuisine, rating) narrow candidates; **Groq** ranks them and writes short explanations, with a deterministic fallback when no API key is set.

## Setup

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `GROQ_API_KEY` (or `LLM_API_KEY`) for Groq ranking. Offline / fallback mode works without a key.

## Required environment variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `HF_DATASET_ID` | No | Hugging Face dataset id (default set in `.env.example`) |
| `DATASET_CACHE_DIR` | No | Local cache for preprocessed restaurants |
| `GROQ_API_KEY` / `LLM_API_KEY` | No* | Groq API key (*needed for LLM path) |
| `LLM_BASE_URL` | No | Default `https://api.groq.com/openai/v1` |
| `LLM_MODEL` | No | Default `openai/gpt-oss-20b` |
| `TOP_K_CANDIDATES` | No | Max candidates sent to the LLM |
| `TOP_N_RESULTS` | No | Recommendations shown in the UI |
| `BUDGET_LOW_MAX` / `BUDGET_MEDIUM_MAX` | No | Cost → budget band thresholds |

## Run

### Next.js frontend + FastAPI backend (recommended)

Two processes: the API on port 8000, and the Next.js app on port 3000 (it proxies `/api/*` to the API).

```bash
# 1. API (from the project root, venv active)
uvicorn src.api.main:app --reload --port 8000

# 2. Frontend (requires Node.js 20+)
cd web
npm install
npm run dev            # http://localhost:3000
```

To point the frontend at a different API address, set `BACKEND_URL` in `web/.env.local` (default `http://127.0.0.1:8000`).

### Streamlit UI (original)

```bash
streamlit run src/app.py

# Config check
python -c "from src.config import settings; print(settings.llm_base_url, settings.llm_model, settings.llm_configured)"

# Offline recommend (Phase 3 deterministic path)
python -c "from src.models import UserPreferences; from src.services.recommend import recommend; r=recommend(UserPreferences(location='Koramangala', cuisine='chinese')); print(r.meta, [i.restaurant.name for i in r.items])"
```

See [docs/demo.md](docs/demo.md) for sample preference combinations (narrow match, broad prefs, no match).

## Docs

- [Problem statement](docs/problemstatement.md)
- [Architecture](docs/architecture.md)
- [Implementation plan](docs/implementation-plan.md)
- [UI demo script](docs/demo.md)

## Project layout

```text
src/           app, config, models, data, services, ui
tests/         pytest suite
docs/          design and plan
```
