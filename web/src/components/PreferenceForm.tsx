"use client";

import type { CSSProperties, ReactNode } from "react";
import { BUDGET_LABELS, BUDGET_OPTIONS, NOTES_MAX, ANY } from "@/lib/preferences";
import { formatRatingFloor } from "@/lib/format";
import type { Budget, Options, Preferences } from "@/lib/types";
import { ChevronIcon, PinIcon, ResetIcon, SparkIcon } from "./icons";
import { controlClass } from "./ui";

type Props = {
  prefs: Preferences;
  options: Options;
  loading: boolean;
  onChange: (patch: Partial<Preferences>) => void;
  onSubmit: () => void;
  onReset: () => void;
};

export function PreferenceForm({ prefs, options, loading, onChange, onSubmit, onReset }: Props) {
  const fillPct = `${(prefs.minRating / 5) * 100}%`;

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit();
      }}
      className="relative overflow-hidden rounded-3xl border border-stroke bg-s1 p-6 shadow-[0_8px_24px_-4px_rgba(0,0,0,0.45)]"
      aria-label="Restaurant preferences"
    >
      <div
        aria-hidden="true"
        className="absolute inset-x-0 top-0 h-0.5 bg-linear-to-r from-transparent via-amber to-transparent opacity-60"
      />

      <div className="mb-6">
        <h2 className="font-serif text-[1.35rem] font-medium text-ink">Taste Directives</h2>
        <p className="mt-0.5 text-xs text-muted">Configure your dining preferences</p>
      </div>

      <div className="space-y-5">
        <Field id="location" label="Location">
          <SelectWithIcon
            id="location"
            icon={<PinIcon className="text-amber" />}
            value={prefs.location}
            onChange={(v) => onChange({ location: v })}
            options={[ANY, ...options.locations]}
          />
        </Field>

        <Field id="cuisine" label="Cuisine">
          <SelectWithIcon
            id="cuisine"
            icon={<span className="text-sm">🍽</span>}
            value={prefs.cuisine}
            onChange={(v) => onChange({ cuisine: v })}
            options={[ANY, ...options.cuisines]}
          />
        </Field>

        <div className="space-y-1.5">
          <span id="budget-label" className="block text-xs font-semibold text-ink">
            Budget
          </span>
          <div
            role="group"
            aria-labelledby="budget-label"
            className="grid grid-cols-4 gap-1 rounded-full border border-stroke bg-base p-1"
          >
            {BUDGET_OPTIONS.map((b: Budget) => {
              const active = prefs.budget === b;
              return (
                <button
                  key={b}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onChange({ budget: b })}
                  className={`rounded-full px-1 py-1.5 text-xs transition ${
                    active
                      ? "border border-stroke-hi bg-s2 font-bold text-flame shadow-[0_2px_8px_rgba(0,0,0,0.4)]"
                      : "border border-transparent font-medium text-ink-3 hover:text-ink"
                  }`}
                >
                  {BUDGET_LABELS[b]}
                </button>
              );
            })}
          </div>
        </div>

        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <label htmlFor="min-rating" className="text-xs font-semibold text-ink">
              Minimum rating
            </label>
            <span className="rounded bg-amber/15 px-2 py-0.5 text-xs font-bold tracking-tight text-flame">
              {formatRatingFloor(prefs.minRating)}
            </span>
          </div>
          <input
            id="min-rating"
            type="range"
            min={0}
            max={5}
            step={0.1}
            value={prefs.minRating}
            onChange={(e) => onChange({ minRating: Number(e.target.value) })}
            className="w-full"
            style={{ "--fill": fillPct } as CSSProperties}
            aria-valuetext={formatRatingFloor(prefs.minRating)}
          />
          <div className="flex justify-between text-[10px] font-bold uppercase tracking-wider text-muted">
            <span>Any</span>
            <span>3.0</span>
            <span>5.0</span>
          </div>
        </div>

        <Field id="top-n" label="How many recommendations?">
          <input
            id="top-n"
            type="number"
            min={1}
            max={20}
            step={1}
            value={prefs.topN}
            onChange={(e) => onChange({ topN: Number(e.target.value) })}
            className={`${controlClass} h-11 px-3.5`}
          />
        </Field>

        <Field
          id="notes"
          label="Additional preferences (optional)"
          trailing={
            <span className="text-[11px] text-muted">
              {prefs.notes.length}/{NOTES_MAX}
            </span>
          }
        >
          <textarea
            id="notes"
            rows={3}
            maxLength={NOTES_MAX}
            value={prefs.notes}
            placeholder="e.g. family-friendly, quiet, outdoor seating"
            onChange={(e) => onChange({ notes: e.target.value })}
            className={`${controlClass} resize-none px-3.5 py-2.5 leading-relaxed`}
          />
          <p className="mt-1 text-[11px] text-muted">Shapes ranking and explanations. Never filters results.</p>
        </Field>
      </div>

      <div className="mt-6 space-y-2">
        <button
          type="submit"
          disabled={loading}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-linear-to-r from-amber to-flame py-3 text-sm font-bold text-base shadow-[0_4px_16px_rgba(249,115,22,0.35)] transition hover:scale-[1.01] hover:shadow-[0_6px_24px_rgba(249,115,22,0.5)] active:scale-[0.99] active:bg-amber-press disabled:cursor-progress disabled:opacity-70 disabled:hover:scale-100"
        >
          <SparkIcon size={16} />
          {loading ? "Finding best matches…" : "Get recommendations"}
        </button>
        <button
          type="button"
          onClick={onReset}
          className="flex w-full items-center justify-center gap-1.5 py-2 text-xs font-medium text-muted transition hover:text-ink"
        >
          <ResetIcon />
          Reset filters
        </button>
      </div>
    </form>
  );
}

function Field({
  id,
  label,
  trailing,
  children,
}: {
  id: string;
  label: string;
  trailing?: ReactNode;
  children: ReactNode;
}) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between">
        <label htmlFor={id} className="text-xs font-semibold text-ink">
          {label}
        </label>
        {trailing}
      </div>
      {children}
    </div>
  );
}

function SelectWithIcon({
  id,
  icon,
  value,
  options,
  onChange,
}: {
  id: string;
  icon: ReactNode;
  value: string;
  options: string[];
  onChange: (value: string) => void;
}) {
  return (
    <div className="relative">
      <span className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2">{icon}</span>
      <select
        id={id}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className={`${controlClass} h-11 cursor-pointer appearance-none pl-10 pr-10`}
      >
        {options.map((o) => (
          <option key={o} value={o} className="bg-s1">
            {o}
          </option>
        ))}
      </select>
      <span className="pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2 text-muted">
        <ChevronIcon size={16} />
      </span>
    </div>
  );
}
