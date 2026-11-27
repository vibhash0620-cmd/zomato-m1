export type Budget = "Any" | "low" | "medium" | "high";

export type Restaurant = {
  id: string;
  name: string;
  location: string;
  cuisine: string[];
  cost: number | string | null;
  budget_band: "low" | "medium" | "high" | null;
  rating: number | null;
};

export type RecommendationItem = {
  rank: number;
  explanation: string;
  restaurant: Restaurant;
};

export type RecommendationResult = {
  summary: string | null;
  items: RecommendationItem[];
  meta: {
    filtered_count: number;
    sent_to_llm: number;
    used_fallback: boolean;
  };
};

export type Options = {
  locations: string[];
  cuisines: string[];
  budgets: string[];
  defaults: { min_rating: number; top_n: number };
};

export type Status = {
  llm_configured: boolean;
  model: string | null;
  top_n_results: number;
  top_k_candidates: number;
  catalog_size: number;
};

/** Form state in the UI. Matches the Streamlit form fields. */
export type Preferences = {
  location: string;
  budget: Budget;
  cuisine: string;
  minRating: number;
  topN: number;
  notes: string;
};

/** What the results area is currently showing. */
export type View =
  | { kind: "idle" }
  | { kind: "loading" }
  | { kind: "validation"; errors: string[] }
  | { kind: "error"; message: string }
  | { kind: "results"; result: RecommendationResult };
