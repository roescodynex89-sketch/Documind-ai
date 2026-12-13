"use client";

import Link from "next/link";
import { FileText, ArrowRight } from "lucide-react";
import { useDocuments } from "@/lib/api/queries";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { StatusPill } from "@/components/shared/status-pill";
import { formatBytes, formatRelative } from "@/components/shared/format";

const STATUS_TONE: Record<string, "success" | "warning" | "error" | "muted"> = {
  COMPLETED: "success",
  PROCESSING: "warning",
  PENDING: "muted",
  FAILED: "error",
};

export function RecentDocuments() {
  const query = useDocuments();

  return (
    <div className="surface-card">
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <h3 className="text-sm font-semibold">Recent documents</h3>
        <Link
          href="/documents"
          className="text-xs text-muted hover:text-fg inline-flex items-center gap-1"
        >
          View all <ArrowRight className="h-3 w-3" />
        </Link>
      </div>

      <QueryBoundary
        query={query}
        skeleton={
          <div className="space-y-2 p-4">
            {[0, 1, 2].map((i) => (
              <div
                key={i}
                className="h-12 animate-pulse rounded-lg bg-elevated"
              />
            ))}
          </div>
        }
        errorTitle="Couldn't load documents"
      >
        {(data) => {
          const items = data.documents.slice(0, 5);
          if (items.length === 0) {
            return (
              <div className="p-6 text-center text-sm text-muted">
                No documents yet.{" "}
                <Link
                  href="/documents"
                  className="text-primary hover:underline"
                >
                  Upload one
                </Link>
                .
              </div>
            );
          }
          return (
            <ul className="divide-y divide-border">
              {items.map((d) => (
                <li key={d.id}>
                  <Link
                    href={`/documents/${d.id}`}
                    className="flex items-center gap-3 px-4 py-3 hover:bg-elevated/50"
                  >
                    <FileText className="h-4 w-4 text-accent" />
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium">
                        {d.filename}
                      </p>
                      <p className="font-mono text-[10px] text-muted">
                        {d.file_type.toUpperCase()} ·{" "}
                        {formatBytes(d.file_size)} · {d.total_chunks} chunks ·{" "}
                        {formatRelative(d.created_at)}
                      </p>
                    </div>
                    <StatusPill tone={STATUS_TONE[d.status] ?? "muted"}>
                      {d.status}
                    </StatusPill>
                  </Link>
                </li>
              ))}
            </ul>
          );
        }}
      </QueryBoundary>
    </div>
  );
}