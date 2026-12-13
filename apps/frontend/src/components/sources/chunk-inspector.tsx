"use client";

import { useState } from "react";
import { Copy, Check } from "lucide-react";
import type { SourceChunk } from "@/lib/api/queries";
import { PageReference } from "./page-reference";

export function ChunkInspector({
  chunk,
  filename,
  fileType,
}: {
  chunk: SourceChunk | null;
  filename: string;
  fileType: string;
}) {
  const [copied, setCopied] = useState(false);
  if (!chunk) {
    return (
      <div className="surface-card flex h-full items-center justify-center p-8 text-center">
        <div>
          <p className="text-sm font-medium">Select a chunk</p>
          <p className="text-muted mt-1 text-xs">
            Choose a chunk from the list to inspect its content.
          </p>
        </div>
      </div>
    );
  }

  const copy = async () => {
    await navigator.clipboard.writeText(chunk.content_preview);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="surface-card flex h-full flex-col overflow-hidden">
      <div className="flex items-start justify-between gap-3 border-b border-border px-4 py-3">
        <div className="min-w-0">
          <p className="truncate text-sm font-semibold">{filename}</p>
          <div className="mt-1">
            <PageReference
              page={chunk.page_number}
              pageEnd={chunk.page_end}
              section={chunk.section}
              chunkIndex={chunk.chunk_index}
            />
          </div>
        </div>
        <button
          type="button"
          onClick={copy}
          className="inline-flex shrink-0 items-center gap-1 rounded-md border border-border bg-elevated px-2 py-1 text-[11px] text-muted hover:text-fg"
        >
          {copied ? (
            <Check className="h-3 w-3 text-success" />
          ) : (
            <Copy className="h-3 w-3" />
          )}
          {copied ? "Copied" : "Copy"}
        </button>
      </div>
      <div className="flex-1 overflow-y-auto p-4">
        <p className="whitespace-pre-wrap font-mono text-[12px] leading-relaxed">
          {chunk.content_preview}
        </p>
        <p className="mt-3 rounded-lg border border-border bg-bg/50 p-2 font-mono text-[10px] text-muted">
          Chunk content is truncated to 200 characters by the backend. Full
          chunks are used internally for retrieval; this view is for citation
          inspection.
        </p>
      </div>
    </div>
  );
}