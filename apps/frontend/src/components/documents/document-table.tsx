"use client";

import { FileText, Trash2, Info } from "lucide-react";
import type { DocumentResponse } from "@/lib/api/types";
import { formatBytes, formatRelative } from "@/components/shared/format";
import { DocumentStatusBadge } from "./document-status-badge";
import { StatusPill } from "@/components/shared/status-pill";

interface Props {
  documents: DocumentResponse[];
  onDetails: (doc: DocumentResponse) => void;
  onDelete: (doc: DocumentResponse) => void;
}

export function DocumentTable({ documents, onDetails, onDelete }: Props) {
  return (
    <div className="surface-card overflow-hidden">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-border bg-sidebar text-[10px] uppercase tracking-wider text-muted">
          <tr>
            <th className="px-4 py-2.5">Filename</th>
            <th className="hidden px-4 py-2.5 md:table-cell">Type</th>
            <th className="hidden px-4 py-2.5 lg:table-cell">Size</th>
            <th className="hidden px-4 py-2.5 lg:table-cell">Chunks</th>
            <th className="px-4 py-2.5">Status</th>
            <th className="hidden px-4 py-2.5 md:table-cell">Added</th>
            <th className="w-24 px-4 py-2.5"></th>
          </tr>
        </thead>
        <tbody className="divide-y divide-border">
          {documents.map((d) => (
            <tr key={d.id} className="hover:bg-elevated/40">
              <td className="px-4 py-3">
                <div className="flex items-center gap-2">
                  <FileText className="h-4 w-4 shrink-0 text-accent" />
                  <div className="min-w-0">
                    <p className="truncate font-medium">{d.filename}</p>
                    {d.document_type === "DEMO" ? (
                      <StatusPill tone="accent" className="mt-0.5">
                        Demo
                      </StatusPill>
                    ) : (
                      <p className="text-muted font-mono text-[10px]">
                        Your upload
                      </p>
                    )}
                  </div>
                </div>
              </td>
              <td className="hidden px-4 py-3 text-xs text-muted md:table-cell">
                {d.file_type.toUpperCase()}
              </td>
              <td className="hidden px-4 py-3 text-xs text-muted lg:table-cell">
                {formatBytes(d.file_size)}
              </td>
              <td className="hidden px-4 py-3 text-xs text-muted lg:table-cell">
                {d.total_chunks}
              </td>
              <td className="px-4 py-3">
                <DocumentStatusBadge status={d.status} />
              </td>
              <td className="hidden px-4 py-3 font-mono text-[10px] text-muted md:table-cell">
                {formatRelative(d.created_at)}
              </td>
              <td className="px-4 py-3 text-right">
                <div className="inline-flex gap-1">
                  <button
                    type="button"
                    onClick={() => onDetails(d)}
                    aria-label="Document details"
                    className="flex h-7 w-7 items-center justify-center rounded-md text-muted hover:bg-elevated hover:text-fg"
                  >
                    <Info className="h-3.5 w-3.5" />
                  </button>
                  {d.document_type === "UPLOAD" && (
                    <button
                      type="button"
                      onClick={() => onDelete(d)}
                      aria-label="Delete document"
                      className="flex h-7 w-7 items-center justify-center rounded-md text-muted hover:bg-error/10 hover:text-error"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}