"use client";

import Link from "next/link";
import { Quote, FileText } from "lucide-react";
import type { SourceCitation } from "@/lib/api/types";

export function SourceCitationChip({
  citation,
}: {
  citation: SourceCitation;
}) {
  const label =
    citation.page_number != null
      ? `p.${citation.page_number}`
      : citation.section
        ? `§ ${citation.section}`
        : `chunk #${citation.chunk_index}`;

  return (
    <Link
      href={`/documents/${citation.document_id}`}
      className="inline-flex items-center gap-1 rounded border border-accent/30 bg-accent/10 px-1.5 py-0.5 font-mono text-[10px] text-accent hover:bg-accent/20"
      title={`Open ${citation.filename}`}
    >
      <Quote className="h-2.5 w-2.5" />
      <span className="max-w-[140px] truncate">{citation.filename}</span>
      <span className="text-accent/60">{label}</span>
    </Link>
  );
}

export function SourceCitationList({
  citations,
}: {
  citations: SourceCitation[];
}) {
  if (citations.length === 0) return null;
  return (
    <div className="mt-2 flex flex-wrap gap-1.5">
      {citations.map((c) => (
        <SourceCitationChip key={c.chunk_id} citation={c} />
      ))}
    </div>
  );
}

export function InlineSourceBadge({
  label,
}: {
  label: string;
}) {
  return (
    <span className="mx-1 inline-flex items-center gap-1 rounded border border-accent/30 bg-accent/10 px-1.5 py-0.5 font-mono text-[10px] align-baseline text-accent">
      <FileText className="h-2.5 w-2.5" />
      {label}
    </span>
  );
}