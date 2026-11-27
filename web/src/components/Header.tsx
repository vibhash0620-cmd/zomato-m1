import type { Status } from "@/lib/types";
import { Pill } from "./ui";
import { SparkIcon } from "./icons";

export function Header({ status }: { status: Status | null }) {
  return (
    <header className="flex flex-col gap-3 rounded-2xl border border-stroke bg-s1/85 px-5 py-4 shadow-[0_12px_32px_-6px_rgba(0,0,0,0.55),0_0_0_1px_rgba(249,115,22,0.08)] backdrop-blur-xl md:flex-row md:items-center md:justify-between">
      <div className="flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-amber/30 bg-amber/15 text-flame">
          <SparkIcon size={18} />
        </div>
        <div>
          <p className="font-serif text-2xl font-semibold leading-none text-flame">BiteMind</p>
          <p className="mt-1 text-[10px] font-bold uppercase tracking-widest text-muted">
            Find your next meal with AI
          </p>
        </div>
      </div>
      <StatusPill status={status} />
    </header>
  );
}

function StatusPill({ status }: { status: Status | null }) {
  if (!status) {
    return <Pill tone="error">API offline</Pill>;
  }
  if (status.llm_configured) {
    return (
      <Pill tone="ok">
        <span className="h-1.5 w-1.5 rounded-full bg-ok" />
        AI ranking · {status.model}
      </Pill>
    );
  }
  return <Pill tone="warn">Rating fallback · no API key</Pill>;
}
