"use client";

import { ChevronRight } from "lucide-react";
import type { SourceChunk } from "@/lib/api/queries";
import { PageReference } from "./page-reference";
import { cn } from "@/lib/utils/cn";

export function SourceCard({
  chunk,
  active,
  onClick,
}: {
  chunk: SourceChunk;
  active: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "w-full rounded-lg border p-3 text-left transition",
        active
          ? "border-primary/50 bg-primary/5"
          : "border-border bg-elevated hover:border-primary/30",
      )}
    >
      <div className="mb-2 flex items-center justify-between">
        <PageReference
          page={chunk.page_number}
          pageEnd={chunk.page_end}
          section={chunk.section}
          chunkIndex={chunk.chunk_index}
        />
        <ChevronRight className="h-3.5 w-3.5 text-muted" />
      </div>
      <p className="line-clamp-3 text-xs leading-relaxed text-muted">
        {chunk.content_preview}
      </p>
    </button>
  );
}