"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api/client";
import type { DocumentResponse } from "@/lib/api/types";
import { formatBytes } from "@/components/shared/format";
import { DocumentStatusBadge } from "./document-status-badge";

export function DocumentDetailsDialog({
  doc,
  onClose,
}: {
  doc: DocumentResponse;
  onClose: () => void;
}) {
  const [sources, setSources] = useState<
    Awaited<ReturnType<typeof fetchSources>> | null
  >(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetchSources(doc.id)
      .then((s) => !cancelled && setSources(s))
      .catch((e) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, [doc.id]);

  return (
    <div
      role="dialog"
      aria-modal="true"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="surface-card max-h-[80vh] w-full max-w-2xl overflow-y-auto p-6"
      >
        <div className="mb-4 flex items-start justify-between gap-3">
          <div className="min-w-0">
            <h2 className="truncate text-lg font-semibold">{doc.filename}</h2>
            <p className="text-muted font-mono text-xs">
              {doc.document_type === "DEMO" ? "Demo document" : "Your upload"}
            </p>
          </div>
          <DocumentStatusBadge status={doc.status} />
        </div>

        <dl className="grid grid-cols-2 gap-3 text-xs">
          <Row label="Type" value={doc.file_type.toUpperCase()} />
          <Row label="Size" value={formatBytes(doc.file_size)} />
          <Row label="Pages" value={doc.total_pages} />
          <Row label="Chunks" value={doc.total_chunks} />
          <Row
            label="Created"
            value={new Date(doc.created_at).toLocaleString()}
          />
          <Row
            label="Updated"
            value={new Date(doc.updated_at).toLocaleString()}
          />
        </dl>

        {doc.error_message && (
          <div className="mt-4 rounded-lg border border-error/30 bg-error/10 p-3 text-xs text-error">
            {doc.error_message}
          </div>
        )}

        <div className="mt-5">
          <h3 className="mb-2 text-sm font-semibold">Chunks</h3>
          {error && <p className="text-xs text-error">{error}</p>}
          {!sources && !error && (
            <div className="space-y-2">
              {[0, 1, 2].map((i) => (
                <div
                  key={i}
                  className="h-12 animate-pulse rounded bg-elevated"
                />
              ))}
            </div>
          )}
          {sources && sources.chunks.length === 0 && (
            <p className="text-muted text-xs">No chunks available.</p>
          )}
          {sources && sources.chunks.length > 0 && (
            <ul className="space-y-2">
              {sources.chunks.slice(0, 5).map((c) => (
                <li
                  key={c.chunk_id}
                  className="rounded-lg border border-border bg-elevated p-3"
                >
                  <p className="font-mono text-[10px] uppercase tracking-wider text-muted">
                    chunk #{c.chunk_index}
                    {c.page_number != null && ` · p.${c.page_number}`}
                    {c.section && ` · § ${c.section}`}
                  </p>
                  <p className="mt-1 line-clamp-2 text-xs">{c.content_preview}</p>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="mt-6 flex justify-end">
          <button
            type="button"
            onClick={onClose}
            className="rounded-md border border-border bg-elevated px-3 py-1.5 text-xs hover:border-[#A78BFA]"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}

function Row({
  label,
  value,
}: {
  label: string;
  value: string | number;
}) {
  return (
    <div>
      <dt className="font-mono text-[10px] uppercase tracking-wider text-muted">
        {label}
      </dt>
      <dd className="mt-0.5 text-xs">{value}</dd>
    </div>
  );
}

async function fetchSources(documentId: string) {
  return apiRequest<{
    document_id: string;
    filename: string;
    file_type: string;
    total_chunks: number;
    chunks: Array<{
      chunk_id: string;
      chunk_index: number;
      page_number: number | null;
      page_end: number | null;
      section: string | null;
      content_preview: string;
    }>;
  }>(`/api/v1/sources/${documentId}`);
}