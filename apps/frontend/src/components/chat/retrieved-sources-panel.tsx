"use client";

import Link from "next/link";
import { Layers, FileText, ChevronRight } from "lucide-react";
import type { SourceCitation } from "@/lib/api/types";
import { StatusPill } from "@/components/shared/status-pill";

export function RetrievedSourcesPanel({
  sources,
  retrieval,
}: {
  sources: SourceCitation[];
  retrieval?: { top_k: number; threshold: number; chunks_returned: number };
}) {
  return (
    <aside className="surface-card flex h-full flex-col">
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <div className="flex items-center gap-2">
          <Layers className="h-4 w-4 text-accent" />
          <h3 className="text-sm font-semibold">Retrieved sources</h3>
        </div>
        {retrieval && (
          <StatusPill tone="muted">
            {retrieval.chunks_returned}/{retrieval.top_k}
          </StatusPill>
        )}
      </div>

      <div className="flex-1 overflow-y-auto p-3">
        {sources.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center px-4 text-center">
            <FileText className="mb-2 h-5 w-5 text-muted" />
            <p className="text-xs text-muted">
              No sources yet. Ask a question to see the retrieved chunks.
            </p>
          </div>
        ) : (
          <ul className="space-y-2">
            {sources.map((c) => (
              <li key={c.chunk_id}>
                <Link
                  href={`/documents/${c.document_id}`}
                  className="block rounded-lg border border-border bg-elevated p-3 transition hover:border-primary/40"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate text-xs font-medium">
                        {c.filename}
                      </p>
                      <p className="mt-0.5 font-mono text-[10px] text-muted">
                        chunk #{c.chunk_index}
                        {c.page_number != null && ` · p.${c.page_number}`}
                        {c.section && ` · § ${c.section}`}
                      </p>
                    </div>
                    <ChevronRight className="h-3.5 w-3.5 shrink-0 text-muted" />
                  </div>
                  <p className="mt-2 font-mono text-[10px] text-muted">
                    similarity {c.similarity.toFixed(3)}
                  </p>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>

      {retrieval && (
        <div className="border-t border-border px-4 py-2 font-mono text-[10px] text-muted">
          top_k={retrieval.top_k} · threshold={retrieval.threshold}
        </div>
      )}
    </aside>
  );
}