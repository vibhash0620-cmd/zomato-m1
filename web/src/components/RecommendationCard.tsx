import { formatCost, formatCuisine, formatRating } from "@/lib/format";
import type { RecommendationItem } from "@/lib/types";
import { PinIcon, StarIcon } from "./icons";

export function RecommendationCard({ item }: { item: RecommendationItem }) {
  const { restaurant: r, rank, explanation } = item;
  const cost = formatCost(r);

  return (
    <article className="animate-rise flex gap-5 rounded-2xl border border-stroke bg-s2 p-5 shadow-[0_8px_24px_-4px_rgba(0,0,0,0.45)] transition hover:border-stroke-hi hover:bg-s3 hover:shadow-[0_12px_32px_-6px_rgba(0,0,0,0.55),0_0_0_1px_rgba(249,115,22,0.12)] max-sm:flex-col max-sm:gap-3">
      <div className="flex w-14 shrink-0 flex-col items-center gap-2 max-sm:w-auto max-sm:flex-row">
        <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-amber/35 bg-amber/10 font-serif text-2xl font-semibold text-flame">
          {rank}
        </div>
        {rank === 1 && (
          <span className="text-center text-[9px] font-bold uppercase leading-tight tracking-widest text-flame">
            Top match
          </span>
        )}
      </div>

      <div className="min-w-0 flex-1">
        <h3 className="font-serif text-xl font-semibold leading-7 text-ink">{r.name}</h3>
        <p className="mt-0.5 flex items-center gap-1.5 text-[13px] text-ink-2">
          <PinIcon className="shrink-0 text-amber" />
          <span>{r.location}</span>
        </p>

        {r.cuisine.length > 0 && (
          <ul className="mt-3 flex flex-wrap gap-1.5">
            {r.cuisine.map((c) => (
              <li
                key={c}
                className="rounded-full border border-stroke bg-s1 px-2.5 py-0.5 text-xs font-medium text-ink-2"
              >
                {formatCuisine(c)}
              </li>
            ))}
          </ul>
        )}

        <div className="mt-3 flex flex-wrap items-center gap-x-3 gap-y-1 text-[13px]">
          <div className="flex items-center gap-1.5 text-amber">
            <StarIcon />
            <span className="sr-only">Rating</span>
            <strong className="text-lg font-semibold text-ink">{formatRating(r.rating)}</strong>
          </div>
          <span className="text-muted" aria-hidden="true">
            •
          </span>
          <div className="flex flex-wrap items-center gap-x-2">
            {cost.band && <span className="font-bold text-flame">{cost.band}</span>}
            {cost.amount ? (
              <span className="text-ink-2">{cost.amount}</span>
            ) : (
              !cost.band && <span className="text-muted">Cost unavailable</span>
            )}
          </div>
        </div>

        <div className="mt-4 rounded-lg border-l-2 border-amber bg-s1 px-4 py-3">
          <p className="text-[10px] font-bold uppercase tracking-widest text-flame">Why BiteMind recommends this</p>
          <p className="mt-1.5 font-serif text-[15px] italic leading-6 text-ink-2">
            {explanation?.trim() || "No explanation available."}
          </p>
        </div>
      </div>
    </article>
  );
}
