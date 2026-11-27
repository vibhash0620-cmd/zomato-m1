import type { Budget, Options, Preferences } from "./types";

export const ANY = "Any";
export const BUDGET_OPTIONS: Budget[] = ["Any", "low", "medium", "high"];
export const BUDGET_LABELS: Record<Budget, string> = {
  Any: "Any",
  low: "₹ Low",
  medium: "₹₹ Med",
  high: "₹₹₹ High",
};
export const NOTES_MAX = 500;

export function defaultPreferences(options: Options): Preferences {
  return {
    location: ANY,
    budget: "Any",
    cuisine: ANY,
    minRating: options.defaults.min_rating,
    topN: options.defaults.top_n,
    notes: "",
  };
}

export type Relaxation = { label: string; patch: Partial<Preferences> };

/** Suggested ways to widen a search that returned nothing. */
export function relaxationsFor(p: Preferences): Relaxation[] {
  const out: Relaxation[] = [];
  if (p.minRating > 0) {
    const lower = Math.max(0, Math.round((p.minRating - 0.5) * 10) / 10);
    out.push({
      label: lower === 0 ? "Remove rating floor" : `Lower rating to ${lower.toFixed(1)}+`,
      patch: { minRating: lower },
    });
  }
  if (p.location !== ANY) out.push({ label: "Search all locations", patch: { location: ANY } });
  if (p.cuisine !== ANY) out.push({ label: "Any cuisine", patch: { cuisine: ANY } });
  if (p.budget !== "Any") out.push({ label: "Any budget", patch: { budget: "Any" } });
  return out;
}

/** Maps UI state to the snake_case body expected by POST /api/recommendations. */
export function toRequestBody(p: Preferences) {
  return {
    location: p.location,
    budget: p.budget,
    cuisine: p.cuisine,
    min_rating: p.minRating,
    top_n: p.topN,
    additional_notes: p.notes.trim() || null,
  };
}
