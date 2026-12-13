"use client";

import { Search } from "lucide-react";

type Filter = "all" | "demo" | "upload";

export function DocumentsToolbar({
  query,
  onQueryChange,
  filter,
  onFilterChange,
}: {
  query: string;
  onQueryChange: (q: string) => void;
  filter: Filter;
  onFilterChange: (f: Filter) => void;
}) {
  return (
    <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
      <div className="relative flex-1">
        <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
        <input
          type="search"
          value={query}
          onChange={(e) => onQueryChange(e.target.value)}
          placeholder="Search by filename…"
          className="w-full rounded-lg border border-border bg-elevated py-2 pl-9 pr-3 text-sm placeholder:text-muted focus:border-primary focus:outline-none"
        />
      </div>
      <div className="flex gap-1 rounded-lg border border-border bg-elevated p-1">
        {(["all", "demo", "upload"] as const).map((f) => (
          <button
            key={f}
            type="button"
            onClick={() => onFilterChange(f)}
            className={
              "rounded-md px-3 py-1 text-xs font-medium capitalize transition " +
              (filter === f
                ? "bg-primary/15 text-primary"
                : "text-muted hover:text-fg")
            }
          >
            {f === "upload" ? "My uploads" : f}
          </button>
        ))}
      </div>
    </div>
  );
}