export function Footer() {
  return (
    <footer className="mt-12 flex flex-col gap-6 border-t border-stroke pt-6 md:flex-row md:items-end md:justify-between">
      <div>
        <p className="font-serif text-lg font-semibold text-flame">
          BiteMind
          <span className="ml-2 rounded-full bg-amber/15 px-2 py-0.5 align-middle font-sans text-[10px] font-bold uppercase tracking-widest text-flame">
            AI Concierge
          </span>
        </p>
        <p className="mt-2 font-serif text-sm italic text-ink-2">
          Filters narrow the table. The model explains the choice.
        </p>
      </div>
      <p className="max-w-md text-xs text-muted md:text-right">
        Data from the Zomato restaurant dataset on Hugging Face. Explanations are AI-generated and may be imperfect.
      </p>
    </footer>
  );
}
