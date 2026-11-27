import type { Preferences, RecommendationResult, View } from "@/lib/types";
import { relaxationsFor, type Relaxation } from "@/lib/preferences";
import { RecommendationCard } from "./RecommendationCard";
import { SearchOffIcon, SparkIcon } from "./icons";
import { Eyebrow, Notice, Pill } from "./ui";

type Props = {
  view: View;
  submitted: Preferences | null;
  llmConfigured: boolean;
  onRetry: () => void;
  onRelax: (patch: Relaxation["patch"]) => void;
  onReset: () => void;
};

export function ResultsPanel({ view, submitted, llmConfigured, onRetry, onRelax, onReset }: Props) {
  switch (view.kind) {
    case "idle":
      return <IdleState />;

    case "loading":
      return <LoadingState />;

    case "validation":
      return (
        <div className="space-y-3">
          {view.errors.map((message) => (
            <Notice key={message} tone="error" title="Check your preferences">
              {message}
            </Notice>
          ))}
        </div>
      );

    case "error":
      return (
        <Notice
          tone="error"
          title="Recommendation engine temporarily unavailable"
          action={
            <button
              type="button"
              onClick={onRetry}
              className="shrink-0 rounded-lg border border-stroke px-4 py-2 text-xs font-semibold text-ink transition hover:border-stroke-hi hover:bg-s3"
            >
              Retry
            </button>
          }
        >
          {view.message}
        </Notice>
      );

    case "results":
      return (
        <Results
          result={view.result}
          submitted={submitted}
          llmConfigured={llmConfigured}
          onRelax={onRelax}
          onReset={onReset}
        />
      );
  }
}

function IdleState() {
  return (
    <div className="animate-rise rounded-3xl border border-stroke bg-s2 px-7 py-12 text-center">
      <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full border border-amber/30 bg-amber/10 text-flame">
        <SparkIcon size={24} />
      </div>
      <h2 className="font-serif text-2xl font-semibold text-ink">Awaiting your palate</h2>
      <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-ink-3">
        Choose a location, budget, and rating floor, then add any notes about the mood you want. Your ranked shortlist
        will appear here.
      </p>
    </div>
  );
}

function LoadingState() {
  return (
    <div role="status" aria-live="polite" className="space-y-4">
      <div className="animate-rise flex gap-3 rounded-xl border border-stroke bg-linear-to-br from-s3 via-s2 to-s1 p-5">
        <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-amber/15 text-flame">
          <SparkIcon size={18} />
        </div>
        <div>
          <Eyebrow>BiteMind is thinking</Eyebrow>
          <p className="mt-1.5 font-serif text-[15px] italic text-ink-2">
            Filtering the catalog and drafting personalised explanations…
          </p>
        </div>
      </div>
      {[0, 1, 2].map((i) => (
        <div key={i} className="flex gap-5 rounded-2xl border border-stroke bg-s2 p-5">
          <div className="animate-shimmer h-12 w-12 shrink-0 rounded-xl" />
          <div className="flex-1 space-y-3">
            <div className="animate-shimmer h-5 w-1/2 rounded-md" />
            <div className="animate-shimmer h-3 w-1/3 rounded-md" />
            <div className="animate-shimmer h-3 w-11/12 rounded-md" />
            <div className="animate-shimmer h-16 w-full rounded-lg" />
          </div>
        </div>
      ))}
    </div>
  );
}

function Results({
  result,
  submitted,
  llmConfigured,
  onRelax,
  onReset,
}: {
  result: RecommendationResult;
  submitted: Preferences | null;
  llmConfigured: boolean;
  onRelax: (patch: Relaxation["patch"]) => void;
  onReset: () => void;
}) {
  if (result.items.length === 0) {
    return <EmptyState submitted={submitted} onRelax={onRelax} onReset={onReset} />;
  }

  const { meta } = result;
  return (
    <div className="space-y-4">
      {meta.used_fallback && (
        <Notice tone="warn" title="Fallback mode">
          {llmConfigured
            ? "AI ranking was unavailable for this request. Showing top matches by rating."
            : "AI ranking is off (no API key). Showing top matches by rating."}
        </Notice>
      )}

      {result.summary && (
        <div className="animate-rise relative flex gap-3.5 overflow-hidden rounded-2xl border border-stroke bg-linear-to-br from-s3 via-s2 to-s1 py-4 pl-6 pr-5">
          <span aria-hidden="true" className="absolute inset-y-0 left-0 w-1.5 bg-amber" />
          <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-amber/15 text-flame">
            <SparkIcon size={18} />
          </div>
          <div>
            <Eyebrow>BiteMind Synthesis</Eyebrow>
            <p className="mt-1.5 font-serif text-[15px] italic leading-6 text-ink-2">“{result.summary}”</p>
          </div>
        </div>
      )}

      <div className="flex flex-col gap-3 px-1 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap items-baseline gap-x-3">
          <h2 className="text-lg font-semibold tracking-tight text-ink">Curation Registry</h2>
          <p className="text-xs text-muted">
            Showing {result.items.length} of {meta.filtered_count} matches
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {meta.used_fallback ? (
            <Pill tone="warn">Rating fallback</Pill>
          ) : (
            <Pill tone="accent">
              <SparkIcon size={12} />
              AI ranked
            </Pill>
          )}
          <Pill>Sent to LLM · {meta.sent_to_llm}</Pill>
        </div>
      </div>

      <div className="space-y-4">
        {result.items.map((item) => (
          <RecommendationCard key={`${item.restaurant.id}-${item.rank}`} item={item} />
        ))}
      </div>
    </div>
  );
}

function EmptyState({
  submitted,
  onRelax,
  onReset,
}: {
  submitted: Preferences | null;
  onRelax: (patch: Relaxation["patch"]) => void;
  onReset: () => void;
}) {
  const relaxations = submitted ? relaxationsFor(submitted) : [];

  return (
    <div className="animate-rise rounded-3xl border border-stroke bg-s2 px-7 py-10 text-center">
      <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full border border-amber/30 bg-amber/10 text-flame">
        <SearchOffIcon />
      </div>
      <Eyebrow className="mx-auto w-fit">0 direct matches</Eyebrow>
      <h2 className="mt-2 font-serif text-2xl font-semibold text-ink">No restaurants matched these directives</h2>
      <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-ink-3">
        The catalog has nothing that fits every constraint at once. Try loosening one of the filters below.
      </p>

      {relaxations.length > 0 && (
        <>
          <p className="mt-6 text-[10px] font-bold uppercase tracking-widest text-muted">Try one of these</p>
          <div className="mt-3 flex flex-wrap justify-center gap-2">
            {relaxations.map((r) => (
              <button
                key={r.label}
                type="button"
                onClick={() => onRelax(r.patch)}
                className="rounded-full border border-stroke bg-s1 px-3.5 py-1.5 text-xs font-medium text-ink-2 transition hover:border-amber/50 hover:text-flame"
              >
                {r.label}
              </button>
            ))}
          </div>
        </>
      )}

      <button
        type="button"
        onClick={onReset}
        className="mt-6 inline-flex items-center gap-2 rounded-lg bg-linear-to-r from-amber to-flame px-5 py-2.5 text-sm font-bold text-base shadow-[0_4px_16px_rgba(249,115,22,0.35)] transition hover:scale-[1.01]"
      >
        Reset filters &amp; start over
      </button>
    </div>
  );
}
