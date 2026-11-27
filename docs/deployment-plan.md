# Deployment Plan: BiteMind (Vercel + Railway, free tier)

| | |
| --- | --- |
| **Frontend** | Next.js app in `web/` → **Vercel** (Hobby, free) |
| **Backend** | FastAPI app in `src/api/` → **Railway** (Free plan) |
| **LLM** | Groq (OpenAI-compatible), key held only in Railway variables |
| **Source** | GitHub repo `vibhash0620-cmd/Kickoffproject`, branch `main` |
| **Last reviewed** | 27 Nov 2026. Free-tier terms change often, so re-check the linked pricing pages before launch. |

---

## 1. Target architecture

```mermaid
flowchart LR
    U[Browser] -->|"HTTPS: page + /api/*"| V["Vercel (Next.js, web/)"]
    V -->|"Server Components fetch BACKEND_URL"| R
    V -->|"Rewrite /api/* to BACKEND_URL"| R["Railway (FastAPI, uvicorn)"]
    R -->|"Loads at startup"| C[".cache/restaurants/restaurants.json (46 MB, baked into the image)"]
    R -->|"OpenAI-compatible API"| G[Groq]
```

The browser only ever talks to the Vercel origin. `web/next.config.ts` rewrites `/api/*` to the Railway URL. The server-side bootstrap in `web/src/lib/server-api.ts` calls Railway directly.

Because of this proxy design:

- **No CORS setup is needed.** The API has no CORS middleware, and the browser never calls Railway directly. Do not change `client-api.ts` to call the Railway URL from the browser.
- **The Groq key never reaches the browser or Vercel.** It lives only in Railway.

---

## 2. What I found in the codebase (these shape the plan)

| Finding | Where | Why it matters |
| --- | --- | --- |
| The API loads the whole catalog once at startup (`lifespan`). | `src/api/main.py` | Startup is slow-ish, and `/api/health` only answers once loading finishes. |
| The catalog comes from a disk cache, `.cache/restaurants/restaurants.json` (**46 MB**). If it is missing, the API downloads the dataset from Hugging Face with `datasets`. | `src/data/loader.py` | `.cache/` is **gitignored**, so a fresh Railway build would take the Hugging Face path. That path uses much more RAM and may exceed the Free plan's 0.5 GB limit. **The cache must ship with the deployment** (see §4). |
| The running API uses about **180 MB** of RAM, with a peak of about 210 MB (measured locally with the catalog loaded). | local measurement | It fits Railway Free's 0.5 GB cap with margin, as long as the cache is present. |
| `src/ui/__init__.py` imports `streamlit`, and the API imports `src.ui.catalog`, so **Streamlit is loaded by the API**. | `src/ui/__init__.py`, `src/api/main.py` | Build is bigger and slower than needed, and it adds some RAM. It works as is. See the optional cleanup in §9. |
| `BACKEND_URL` is read in two places. `next.config.ts` bakes the rewrite in at **build time**. `server-api.ts` reads it at request time. | `web/next.config.ts`, `web/src/lib/server-api.ts` | Changing `BACKEND_URL` on Vercel requires a **redeploy**. |
| The home page is `force-dynamic` and fetches `/api/options` and `/api/status` on every load, with no timeout or retry. | `web/src/app/page.tsx` | If Railway is asleep or waking, the first visit may show "Restaurant data unavailable". |
| The LLM key is optional. Without it the API runs in deterministic fallback mode. | `src/config.py` | Deployment works even if the key is missing, but results won't be LLM-ranked. Check `llm_configured` after deploy. |
| The git repo has **no commits yet**. `origin` points at GitHub and the branch is `main`. | `git` | The first step is the initial commit and push. |
| `.env` and `web/.env*` are ignored, and `web/.gitignore` covers `node_modules` and `.next`. | `.gitignore`, `web/.gitignore` | Secrets stay out of the repo. Confirm this before the first push (§4). |

---

## 3. Free-tier limits to plan around

### Railway (Free plan), [pricing docs](https://docs.railway.com/pricing/free-plan)

- **$1 of usage per month**, no credit card, and it does not roll over. It buys roughly 100 MB of RAM for the whole month. At about 200 MB, the API can stay awake for around half a month of continuous time. This is fine if the service sleeps when idle.
- Limits are 1 project, up to 3 services, and **1 vCPU / 0.5 GB RAM per service**.
- Free services run serverless: a service **sleeps after about 5–10 minutes** without outbound traffic and **wakes on the next request**.
- No custom domains, cron jobs, or region choice on Free. The service gets a `*.up.railway.app` domain.
- **New accounts get a 30-day trial** with a one-time $5 grant and no sleeping. When the trial ends or the $5 is spent, **services stop**. Switch to the Free plan and **redeploy**. If the $1 runs out mid-month, services stop until the next cycle.
- Upgrade path: Hobby at $5 per month with $5 of usage included.

### Vercel (Hobby)

- Free for **personal, non-commercial** use. Private GitHub repos are supported.
- Next.js is detected automatically, and every push to `main` deploys.

### Expected user experience

- The first request after an idle period will be slow while Railway wakes. This includes Python startup, the Streamlit import, and loading the 46 MB catalog. **Measure this once deployed**, and treat tens of seconds as plausible.
- Sleeping is acceptable for a demo or portfolio project. It is not suitable for production traffic.

---

## 4. Pre-deployment tasks (do these first, in order)

### 4.1 Ship the data cache with the deployment (required)

Chosen approach: **commit `restaurants.json` to the repo** (46 MB, under GitHub's 100 MB per-file limit, though it triggers a size warning above 50 MB). This avoids the Hugging Face download and its memory spike on a 0.5 GB box, and makes startup deterministic.

In `.gitignore`, replace the `.cache/` line with:

```gitignore
.cache/*
!.cache/restaurants/
.cache/restaurants/*.tmp
```

Then verify:

```powershell
git check-ignore -v .cache/restaurants/restaurants.json   # should print nothing (not ignored)
git check-ignore -v .env                                  # should show it IS ignored
```

*Alternative (smaller repo, less deterministic):* keep `.cache/` ignored and bake the cache in at build time by setting the Railway build command to `pip install -r requirements.txt && python -c "from src.data.loader import load_restaurants; load_restaurants()"`. This depends on the build container having enough RAM to download and normalize the dataset. Use it only if you don't want the 46 MB file in git.

### 4.2 Pin the Python version

Add `.python-version` at the repo root so Railway builds with the same version used locally (3.12):

```text
3.12
```

### 4.3 Add Railway config-as-code

Add `railway.toml` at the repo root:

```toml
[build]
builder = "RAILPACK"

[deploy]
startCommand = "uvicorn src.api.main:app --host 0.0.0.0 --port $PORT"
healthcheckPath = "/api/health"
healthcheckTimeout = 180
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 3
```

Notes:

- Railway injects `$PORT`. Do not set `PORT` yourself.
- The health check timeout is generous because `/api/health` only responds after the catalog has loaded.
- If a key in this file is rejected by Railway, set the same values in the dashboard (Service → Settings) instead.

### 4.4 Sanity checks before pushing

```powershell
# from c:\Project, venv active
pytest -q                                   # backend tests pass
cd web; npm ci; npm run lint; npm run build # frontend builds (Node 20+)
```

If `npm` isn't recognized in your shell, it is at `C:\Program Files\nodejs\npm.cmd`.

### 4.5 First commit and push

```powershell
cd c:\Project
git add .
git status                      # confirm .env is NOT listed; confirm restaurants.json IS listed
git commit -m "Initial commit: BiteMind API + Next.js frontend"
git push -u origin main
```

If `git status` shows `.env` or any key, stop and fix `.gitignore` before committing. If a key was ever committed, treat it as leaked and rotate it in the Groq console.

---

## 5. Phase 1: Deploy the backend on Railway

1. Sign in at [railway.com](https://railway.com) with GitHub. You start on the 30-day trial.
2. **New Project → Deploy from GitHub repo →** select `Kickoffproject`. Keep the **root directory as `/`**. The API imports from `src/`, so it must build from the repo root.
3. Confirm the build uses Python 3.12 and installs `requirements.txt`. The first build is slow because of `datasets`, `pyarrow`, `pandas`, and `streamlit`.
4. Add **Variables** (Service → Variables):

   | Variable | Value | Notes |
   | --- | --- | --- |
   | `LLM_API_KEY` | your Groq key | Required for LLM ranking. `GROQ_API_KEY` also works. Mark it sensitive. |
   | `LLM_BASE_URL` | `https://api.groq.com/openai/v1` | Matches the default. |
   | `LLM_MODEL` | `openai/gpt-oss-20b` | Matches the default. |
   | `TOP_K_CANDIDATES` | `20` | Optional. |
   | `TOP_N_RESULTS` | `5` | Optional. |
   | `BUDGET_LOW_MAX` / `BUDGET_MEDIUM_MAX` | `300` / `700` | Optional. |

   Leave `HF_DATASET_ID` and `DATASET_CACHE_DIR` unset so they use their defaults, which already point at the committed cache. Do not paste quotes around values.
5. **Settings → Networking → Generate Domain.** Copy the URL, for example `https://<service>.up.railway.app`, with no trailing slash.
6. Verify the backend:

   ```powershell
   curl https://<service>.up.railway.app/api/health    # {"status":"ok"}
   curl https://<service>.up.railway.app/api/status    # catalog_size > 0, llm_configured true
   curl https://<service>.up.railway.app/api/options   # locations, cuisines, budgets
   ```

   Then check **Deploy Logs** for `Catalog ready: N restaurants`, and the **Metrics** tab to confirm memory stays well under 512 MB.

---

## 6. Phase 2: Deploy the frontend on Vercel

1. Sign in at [vercel.com](https://vercel.com) with GitHub, then **Add New → Project →** import `Kickoffproject`.
2. Set **Root Directory** to `web`. The framework preset should auto-detect as **Next.js**. Leave the install and build commands at their defaults, and use Node.js 20 or newer.
3. Add the environment variable (Production and Preview):

   | Variable | Value |
   | --- | --- |
   | `BACKEND_URL` | `https://<service>.up.railway.app` (no trailing slash) |

   This must be set **before the build**, because the rewrite is baked in at build time.
4. **Deploy.** Vercel gives you a `*.vercel.app` URL.
5. Verify in the browser at the Vercel URL:
   - The page loads with the location and cuisine dropdowns filled in. This confirms the server-side bootstrap reaches Railway.
   - The header shows the LLM as configured.
   - Submit a search. Results appear, and `used_fallback` is false when the key is set. This confirms the `/api/*` rewrite and the Groq call.
   - Submit an invalid or empty combination to confirm the validation and "no matches" states render.

---

## 7. Post-deployment verification checklist

- [ ] `/api/health`, `/api/status`, and `/api/options` respond on the Railway domain.
- [ ] `catalog_size` matches local (the number of restaurants in `restaurants.json`).
- [ ] `llm_configured` is `true`, and a real search returns LLM explanations.
- [ ] The Vercel site loads the form and returns results end to end.
- [ ] **Cold-start test:** wait 10+ minutes, then load the Vercel URL. Note how long it takes and whether the first load shows the "Restaurant data unavailable" notice.
- [ ] Railway memory stays under about 350 MB during searches.
- [ ] Railway usage is on track to stay under the $1 monthly credit (check the Usage page after a few days).
- [ ] No secrets appear in the repo, the Vercel settings, or the browser network tab.

---

## 8. Operations

| Task | How |
| --- | --- |
| Deploy changes | Push to `main`. Railway and Vercel both redeploy automatically. |
| Change the API URL | Update `BACKEND_URL` on Vercel, then **redeploy** (the rewrite is baked in at build). |
| Rotate the Groq key | Update `LLM_API_KEY` in Railway. The service restarts. Nothing changes on Vercel. |
| View logs | Railway: Deployments → Deploy Logs. Vercel: Deployments → Logs. |
| Roll back | Vercel: promote a previous deployment. Railway: redeploy an earlier deployment from the Deployments tab. |
| Trial ends (about day 30) | Switch the workspace to the Free plan **and redeploy**, or services stay stopped. Expect sleep behavior from then on. |
| Credit exhausted | Services stop until the next billing cycle. Either wait, reduce traffic, or move to Hobby ($5 per month). |

---

## 9. Risks and mitigations

| Risk | Likelihood | Mitigation |
| --- | --- | --- |
| Cold start makes the first page load show "Restaurant data unavailable" because the server fetch has no retry or timeout. | High on Free | Accept for a demo, or add a short retry or timeout in `loadBootstrap()` (small change in `web/src/lib/server-api.ts`). Do **not** add a keep-warm pinger, because it burns the $1 credit. |
| Out-of-memory on 0.5 GB. | Low with the cache committed, high without it. | Ship the cache (§4.1). Watch Metrics. Upgrade to Hobby if it ever restarts. |
| $1 monthly credit runs out, so the API stops. | Medium with real traffic | Monitor Usage. Reduce traffic. Upgrade to Hobby ($5). |
| Trial expires after 30 days and services stop. | Certain | Switch to the Free plan and redeploy on day 30 (§8). |
| Public API URL lets anyone spend your Groq quota. | Medium | Set a spend or usage limit in the Groq console. Optionally add a shared-secret header, which Vercel's rewrite can add and FastAPI can check. |
| Large 46 MB file in git history. | Certain, low impact | Accepted trade-off. Only commit regenerated caches when the dataset changes. |
| Streamlit pulled in by the API makes builds and cold starts slower. | Certain, low to medium impact | Optional cleanup below. |
| Hugging Face dataset changes or goes away. | Low | The committed cache makes runtime independent of Hugging Face. |

### Optional cleanup (not required for the first deploy)

1. **Stop the API importing Streamlit.** Make `src/ui/__init__.py` lazy (or have `src/api/main.py` import `src.ui.catalog` and `src.ui.preferences` without triggering the Streamlit-based `results` module). Then split dependencies into `requirements-api.txt` (fastapi, uvicorn, openai, python-dotenv, plus `datasets` only if you keep the Hugging Face fallback) and keep Streamlit for local use. This cuts build time, image size, and RAM.
2. **Add a retry and timeout** to `getJson()` in `web/src/lib/server-api.ts` so one cold start doesn't produce an error page.
3. **Add a friendly "warming up" state** in the UI when the first fetch fails.

---

## 10. Rollout order (summary)

1. Update `.gitignore`, add `.python-version` and `railway.toml` (§4.1–4.3).
2. Run tests and the frontend build locally (§4.4).
3. First commit and push to GitHub (§4.5).
4. Deploy the backend on Railway, add variables, generate the domain, and verify (§5).
5. Deploy the frontend on Vercel with `BACKEND_URL` set to the Railway domain, and verify (§6).
6. Run the post-deployment checklist, including the cold-start test (§7).
7. Put a reminder in your calendar for **day 28 of the Railway trial** to switch to the Free plan and redeploy (§8).

---

## 11. Estimated effort and cost

| | |
| --- | --- |
| **Effort** | About 1–2 hours for the first deploy, mostly waiting on the first Railway build. |
| **Cost** | $0. Railway Free ($1 usage credit) and Vercel Hobby. |
| **Upgrade path** | Railway Hobby at $5 per month removes the $1 cap and the sleeping. Vercel Pro is only needed for commercial use. |
