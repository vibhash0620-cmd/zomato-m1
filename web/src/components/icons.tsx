type IconProps = { className?: string; size?: number };

function Filled({ d, className, size = 16 }: IconProps & { d: string }) {
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} fill="currentColor" className={className} aria-hidden="true">
      <path d={d} />
    </svg>
  );
}

function Stroked({ d, className, size = 16 }: IconProps & { d: string }) {
  return (
    <svg
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      stroke="currentColor"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
    >
      <path d={d} />
    </svg>
  );
}

export const SparkIcon = (p: IconProps) => (
  <Filled {...p} d="M12 2l1.8 5.7L20 9.5l-5.2 3.8L16.5 20 12 16.3 7.5 20l1.7-6.7L4 9.5l6.2-1.8z" />
);

export const StarIcon = (p: IconProps) => (
  <Filled {...p} size={p.size ?? 15} d="M12 2l2.9 6.9 7.1.6-5.4 4.7 1.7 7.1L12 17.6 5.7 21.3l1.7-7.1L2 9.5l7.1-.6z" />
);

export const PinIcon = (p: IconProps) => (
  <Filled
    {...p}
    size={p.size ?? 14}
    d="M12 2a7 7 0 00-7 7c0 5.3 7 13 7 13s7-7.7 7-13a7 7 0 00-7-7zm0 9.5A2.5 2.5 0 119.5 9 2.5 2.5 0 0112 11.5z"
  />
);

export const ChevronIcon = (p: IconProps) => <Stroked {...p} size={p.size ?? 16} d="M6 9l6 6 6-6" />;

export const ResetIcon = (p: IconProps) => (
  <Stroked {...p} size={p.size ?? 14} d="M3 12a9 9 0 109-9 9.75 9.75 0 00-6.7 2.7L3 8M3 3v5h5" />
);

export const AlertIcon = (p: IconProps) => (
  <Stroked {...p} size={p.size ?? 18} d="M12 9v4m0 4h.01M10.3 3.9L1.8 18a2 2 0 001.7 3h17a2 2 0 001.7-3L13.7 3.9a2 2 0 00-3.4 0z" />
);

export const SearchOffIcon = (p: IconProps) => (
  <Stroked {...p} size={p.size ?? 26} d="M21 21l-4.3-4.3M10.5 18a7.5 7.5 0 110-15 7.5 7.5 0 010 15zM3 3l18 18" />
);
