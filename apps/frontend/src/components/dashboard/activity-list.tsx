"use client";

import { FileText, CheckCircle2, AlertTriangle } from "lucide-react";
import { useDocuments } from "@/lib/api/queries";
import { formatRelative } from "@/components/shared/format";

export function ActivityList() {
  const query = useDocuments();

  if (query.isPending) {
    return (
      <div className="surface-card space-y-2 p-4">
        {[0, 1, 2].map((i) => (
          <div key={i} className="h-8 animate-pulse rounded bg-elevated" />
        ))}
      </div>
    );
  }

  const docs = query.data?.documents ?? [];

  if (docs.length === 0) {
    return (
      <div className="surface-card p-6 text-center text-sm text-muted">
        No activity yet.
      </div>
    );
  }

  const events = docs.slice(0, 6).map((d) => {
    const icon =
      d.status === "FAILED"
        ? AlertTriangle
        : d.status === "COMPLETED"
          ? CheckCircle2
          : FileText;
    const tone =
      d.status === "FAILED"
        ? "text-error"
        : d.status === "COMPLETED"
          ? "text-success"
          : "text-muted";
    return {
      id: d.id,
      Icon: icon,
      tone,
      text:
        d.status === "FAILED"
          ? `Processing failed for ${d.filename}`
          : d.status === "COMPLETED"
            ? `Ingested ${d.filename} (${d.total_chunks} chunks)`
            : `${d.status} — ${d.filename}`,
      when: formatRelative(d.updated_at),
    };
  });

  return (
    <div className="surface-card p-4">
      <ul className="space-y-2.5">
        {events.map((e) => (
          <li key={e.id} className="flex items-start gap-2.5">
            <e.Icon className={`mt-0.5 h-3.5 w-3.5 shrink-0 ${e.tone}`} />
            <div className="min-w-0 flex-1">
              <p className="truncate text-xs leading-relaxed">{e.text}</p>
              <p className="font-mono text-[10px] text-muted">{e.when}</p>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}