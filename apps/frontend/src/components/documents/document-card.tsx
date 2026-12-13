"use client";

import { FileText, Trash2, Info } from "lucide-react";
import type { DocumentResponse } from "@/lib/api/types";
import { formatBytes, formatRelative } from "@/components/shared/format";
import { DocumentStatusBadge } from "./document-status-badge";
import { StatusPill } from "@/components/shared/status-pill";

export function DocumentCard({
  doc,
  onDetails,
  onDelete,
}: {
  doc: DocumentResponse;
  onDetails: () => void;
  onDelete: () => void;
}) {
  return (
    <div className="surface-card p-4">
      <div className="flex items-start gap-2">
        <FileText className="mt-0.5 h-4 w-4 shrink-0 text-accent" />
        <div className="min-w-0 flex-1">
          <p className="truncate text-sm font-medium">{doc.filename}</p>
          <p className="text-muted font-mono text-[10px]">
            {doc.file_type.toUpperCase()} · {formatBytes(doc.file_size)} ·{" "}
            {doc.total_chunks} chunks
          </p>
        </div>
        <DocumentStatusBadge status={doc.status} />
      </div>
      <div className="mt-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          {doc.document_type === "DEMO" ? (
            <StatusPill tone="accent">Demo</StatusPill>
          ) : (
            <StatusPill tone="muted">Upload</StatusPill>
          )}
          <span className="font-mono text-[10px] text-muted">
            {formatRelative(doc.created_at)}
          </span>
        </div>
        <div className="flex gap-1">
          <button
            type="button"
            onClick={onDetails}
            aria-label="Details"
            className="flex h-7 w-7 items-center justify-center rounded-md text-muted hover:bg-elevated hover:text-fg"
          >
            <Info className="h-3.5 w-3.5" />
          </button>
          {doc.document_type === "UPLOAD" && (
            <button
              type="button"
              onClick={onDelete}
              aria-label="Delete"
              className="flex h-7 w-7 items-center justify-center rounded-md text-muted hover:bg-error/10 hover:text-error"
            >
              <Trash2 className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}