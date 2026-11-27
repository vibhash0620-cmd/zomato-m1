import type { Restaurant } from "./types";

const BUDGET_TEXT: Record<string, string> = {
  low: "₹ Low",
  medium: "₹₹ Medium",
  high: "₹₹₹ High",
};

export function formatCuisine(value: string): string {
  return value
    .toLowerCase()
    .replace(/\b\p{L}/gu, (ch) => ch.toUpperCase());
}

export function formatRating(rating: number | null): string {
  return rating == null ? "—" : rating.toFixed(1);
}

export function formatRatingFloor(value: number): string {
  return value <= 0 ? "No minimum" : `${value.toFixed(1)}+ ★`;
}

export function formatCost(restaurant: Restaurant): { band: string | null; amount: string | null } {
  const band = restaurant.budget_band ? BUDGET_TEXT[restaurant.budget_band] ?? null : null;
  const cost = restaurant.cost;
  let amount: string | null = null;
  if (typeof cost === "number") {
    amount = `~₹${cost.toLocaleString("en-IN")} for two`;
  } else if (typeof cost === "string" && cost.trim()) {
    amount = cost.trim();
  }
  return { band, amount };
}
