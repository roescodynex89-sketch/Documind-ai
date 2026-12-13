"use client";

import { FileText, ChevronDown } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { DocumentResponse } from "@/lib/api/types";
import { cn } from "@/lib/utils/cn";
import { StatusPill } from "@/components/shared/status-pill";

export function DocumentFilter({
  documents,
  selectedId,
  onChange,
}: {
  documents: DocumentResponse[];
  selectedId: string | null;
  onChange: (id: string | null) => void;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const current = documents.find((d) => d.id === selectedId);

  useEffect(() => {
    if (!open) return;
    const handle = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node))
        setOpen(false);
    };
    document.addEventListener("mousedown", handle);
    return () => document.removeEventListener("mousedown", handle);
  }, [open]);

  return (
    <div ref={ref} className="relative">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        className="inline-flex w-full items-center gap-2 rounded-lg border border-border bg-elevated px-3 py-2 text-sm hover:border-primary/40 sm:w-72"
      >
        <FileText className="h-3.5 w-3.5 shrink-0 text-muted" />
        <span className="min-w-0 flex-1 truncate text-left">
          {current?.filename ?? "All documents"}
        </span>
        <ChevronDown
          className={cn(
            "h-3.5 w-3.5 shrink-0 text-muted transition",
            open && "rotate-180",
          )}
        />
      </button>
      {open && (
        <div className="absolute left-0 top-full z-30 mt-1 w-full min-w-72 rounded-lg border border-border bg-card p-1 shadow-xl sm:w-80">
          <button
            type="button"
            onClick={() => {
              onChange(null);
              setOpen(false);
            }}
            className={cn(
              "flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left text-xs hover:bg-elevated",
              !selectedId && "bg-primary/10 text-primary",
            )}
          >
            All documents
          </button>
          <div className="my-1 h-px bg-border" />
          <div className="max-h-72 overflow-y-auto">
            {documents.map((d) => (
              <button
                key={d.id}
                type="button"
                onClick={() => {
                  onChange(d.id);
                  setOpen(false);
                }}
                className={cn(
                  "flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left text-xs hover:bg-elevated",
                  selectedId === d.id && "bg-primary/10 text-primary",
                )}
              >
                <span className="min-w-0 flex-1 truncate">{d.filename}</span>
                <StatusPill tone="muted">{d.total_chunks}</StatusPill>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}