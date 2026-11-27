import type { ReactNode } from "react";

/** Shared input look: 44px tall, hairline border, amber focus ring. */
export const controlClass =
  "w-full rounded-lg border border-stroke bg-base text-sm text-ink outline-none transition " +
  "placeholder:text-muted hover:border-stroke-hi focus:border-amber focus:ring-[3px] focus:ring-amber/15";

type NoticeProps = {
  tone: "error" | "warn" | "info";
  title: string;
  children?: ReactNode;
  action?: ReactNode;
};

const TONE: Record<NoticeProps["tone"], string> = {
  error: "border-crit/30 border-l-crit",
  warn: "border-warn/30 border-l-warn",
  info: "border-amber/30 border-l-amber",
};

export function Notice({ tone, title, children, action }: NoticeProps) {
  return (
    <div
      role={tone === "error" ? "alert" : "status"}
      className={`animate-rise flex flex-col gap-3 rounded-lg border border-l-[3px] bg-s2 px-4 py-3 sm:flex-row sm:items-center sm:justify-between ${TONE[tone]}`}
    >
      <div>
        <p className="text-sm font-bold text-ink">{title}</p>
        {children && <div className="mt-1 text-[13px] text-ink-2">{children}</div>}
      </div>
      {action}
    </div>
  );
}

export function Pill({
  children,
  tone = "neutral",
  className = "",
}: {
  children: ReactNode;
  tone?: "neutral" | "accent" | "warn" | "ok" | "error";
  className?: string;
}) {
  const tones = {
    neutral: "border-stroke bg-s1 text-ink-2",
    accent: "border-amber/40 bg-amber/12 text-flame",
    warn: "border-warn/35 bg-warn/10 text-warn",
    ok: "border-ok/35 bg-ok/10 text-ok",
    error: "border-crit/35 bg-crit/10 text-crit",
  } as const;
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-semibold ${tones[tone]} ${className}`}
    >
      {children}
    </span>
  );
}

export function Eyebrow({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <p className={`text-[10px] font-bold uppercase tracking-[0.08em] text-flame ${className}`}>{children}</p>
  );
}
