# BiteMind frontend (Next.js)

Next.js (App Router, TypeScript, Tailwind v4) UI for the recommendation API in `src/api/main.py`.

## Run

```bash
# Terminal 1 — API (from the project root)
uvicorn src.api.main:app --reload --port 8000

# Terminal 2 — frontend
cd web
npm install
npm run dev
```

Open http://localhost:3000.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `BACKEND_URL` | `http://127.0.0.1:8000` | FastAPI base URL. Used by `next.config.ts` rewrites (`/api/*`) and by server-side loading. |

## Structure

```text
src/app/          layout, page (Server Component loads options + status), globals.css
src/components/   BiteMindApp (client state), PreferenceForm, ResultsPanel, RecommendationCard, Header, Footer
src/lib/          types, preferences (defaults + relaxations), format, server-api, client-api
```

## Checks

```bash
npm run lint
npm run build
```
