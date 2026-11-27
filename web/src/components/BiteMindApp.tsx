"use client";

import { useCallback, useMemo, useRef, useState } from "react";
import { requestRecommendations } from "@/lib/client-api";
import { defaultPreferences } from "@/lib/preferences";
import type { Options, Preferences, View } from "@/lib/types";
import { PreferenceForm } from "./PreferenceForm";
import { ResultsPanel } from "./ResultsPanel";

type Props = {
  options: Options;
  llmConfigured: boolean;
};

export function BiteMindApp({ options, llmConfigured }: Props) {
  const defaults = useMemo(() => defaultPreferences(options), [options]);
  const [prefs, setPrefs] = useState<Preferences>(defaults);
  const [submitted, setSubmitted] = useState<Preferences | null>(null);
  const [view, setView] = useState<View>({ kind: "idle" });

  // Ignore responses from superseded requests so the newest search always wins.
  const latestRequest = useRef(0);

  const run = useCallback(async (next: Preferences) => {
    const requestId = ++latestRequest.current;
    setSubmitted(next);
    setView({ kind: "loading" });

    const outcome = await requestRecommendations(next);
    if (requestId !== latestRequest.current) return;

    if (outcome.kind === "ok") {
      setView({ kind: "results", result: outcome.result });
    } else if (outcome.kind === "validation") {
      setView({ kind: "validation", errors: outcome.errors });
    } else {
      setView({ kind: "error", message: outcome.message });
    }
  }, []);

  const handleReset = () => {
    latestRequest.current++;
    setPrefs(defaults);
    setSubmitted(null);
    setView({ kind: "idle" });
  };

  const handleRelax = (patch: Partial<Preferences>) => {
    const next = { ...(submitted ?? prefs), ...patch };
    setPrefs(next);
    void run(next);
  };

  return (
    <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-12">
      <aside className="lg:sticky lg:top-6 lg:col-span-5">
        <PreferenceForm
          prefs={prefs}
          options={options}
          loading={view.kind === "loading"}
          onChange={(patch) => setPrefs((p) => ({ ...p, ...patch }))}
          onSubmit={() => void run(prefs)}
          onReset={handleReset}
        />
      </aside>

      <section className="space-y-4 lg:col-span-7" aria-label="Recommendations">
        <ResultsPanel
          view={view}
          submitted={submitted}
          llmConfigured={llmConfigured}
          onRetry={() => void run(submitted ?? prefs)}
          onRelax={handleRelax}
          onReset={handleReset}
        />
      </section>
    </div>
  );
}
