import type { Options, Status } from "./types";

// Server-only helpers: called from Server Components, so they reach FastAPI directly.
const BACKEND_URL = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";

const LOAD_ERROR =
  "Restaurant data could not be loaded. Check that the BiteMind API is running, then refresh.";

// The free-tier backend sleeps when idle and takes a while to wake, so give each
// attempt a generous timeout and retry a few times before reporting an error.
const ATTEMPTS = 3;
const ATTEMPT_TIMEOUT_MS = 25_000;
const RETRY_DELAY_MS = 2_000;

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

async function getJson<T>(path: string): Promise<T> {
  let lastError: unknown;
  for (let attempt = 1; attempt <= ATTEMPTS; attempt++) {
    try {
      const res = await fetch(`${BACKEND_URL}${path}`, {
        cache: "no-store",
        signal: AbortSignal.timeout(ATTEMPT_TIMEOUT_MS),
      });
      if (!res.ok) throw new Error(`${path} responded with ${res.status}`);
      return (await res.json()) as T;
    } catch (err) {
      lastError = err;
      if (attempt < ATTEMPTS) await sleep(RETRY_DELAY_MS);
    }
  }
  throw lastError;
}

export type Bootstrap =
  | { ok: true; options: Options; status: Status }
  | { ok: false; message: string };

export async function loadBootstrap(): Promise<Bootstrap> {
  try {
    const [options, status] = await Promise.all([
      getJson<Options>("/api/options"),
      getJson<Status>("/api/status"),
    ]);
    return { ok: true, options, status };
  } catch (err) {
    console.error("BiteMind API unavailable:", err);
    return { ok: false, message: LOAD_ERROR };
  }
}
