import { toRequestBody } from "./preferences";
import type { Preferences, RecommendationResult } from "./types";

export type Outcome =
  | { kind: "ok"; result: RecommendationResult }
  | { kind: "validation"; errors: string[] }
  | { kind: "system"; message: string };

const SYSTEM_ERROR = "Something went wrong while fetching recommendations. Please try again.";

/** Calls POST /api/recommendations through the Next.js rewrite. */
export async function requestRecommendations(prefs: Preferences): Promise<Outcome> {
  try {
    const res = await fetch("/api/recommendations", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(toRequestBody(prefs)),
    });
    const data = await res.json().catch(() => null);

    if (res.ok) {
      return { kind: "ok", result: data as RecommendationResult };
    }
    if (res.status === 422) {
      // Our own validation returns { errors: [...] }; schema errors return { detail: [...] }.
      const errors: string[] = Array.isArray(data?.errors)
        ? data.errors
        : ["Please check your preferences and try again."];
      return { kind: "validation", errors };
    }
    return {
      kind: "system",
      message: typeof data?.detail === "string" ? data.detail : SYSTEM_ERROR,
    };
  } catch {
    return {
      kind: "system",
      message: "Could not reach the BiteMind API. Check that it is running.",
    };
  }
}
