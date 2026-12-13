export function PageReference({
  page,
  pageEnd,
  section,
  chunkIndex,
}: {
  page: number | null;
  pageEnd: number | null;
  section: string | null;
  chunkIndex: number;
}) {
  const location =
    page != null
      ? pageEnd != null && pageEnd !== page
        ? `pp.${page}-${pageEnd}`
        : `p.${page}`
      : section
        ? `§ ${section}`
        : "no page";

  return (
    <span className="inline-flex items-center gap-1 font-mono text-[10px] text-muted">
      <span className="rounded bg-elevated px-1.5 py-0.5 uppercase tracking-wider text-[9px]">
        {location}
      </span>
      <span>chunk #{chunkIndex}</span>
    </span>
  );
}