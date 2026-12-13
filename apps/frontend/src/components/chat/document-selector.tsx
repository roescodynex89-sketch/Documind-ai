"use client";

import { useDocuments } from "@/lib/api/queries";
import { FileText } from "lucide-react";
import { useState } from "react";

export function DocumentSelector({
  selected,
  onChange,
}: {
  selected: string[];
  onChange: (ids: string[]) => void;
}) {
  const query = useDocuments();
  const [open, setOpen] = useState(false);
  const docs = query.data?.documents ?? [];

  const toggle = (id: string) => {
    onChange(
      selected.includes(id)
        ? selected.filter((x) => x !== id)
        : [...selected, id],
    );
  };

  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        className="inline-flex items-center gap-1.5 rounded-md border border-border bg-elevated px-3 py-1.5 text-xs text-muted hover:text-fg"
      >
        <FileText className="h-3.5 w-3.5" />
        {selected.length === 0
          ? "All documents"
          : `${selected.length} selected`}
      </button>
      {open && (
        <div className="absolute left-0 top-full z-30 mt-1 w-72 rounded-lg border border-border bg-card p-2 shadow-xl">
          {docs.length === 0 ? (
            <p className="p-2 text-xs text-muted">No documents yet.</p>
          ) : (
            <ul className="max-h-72 overflow-y-auto">
              {docs.map((d) => (
                <li key={d.id}>
                  <label className="flex items-center gap-2 rounded-md px-2 py-1.5 text-xs hover:bg-elevated">
                    <input
                      type="checkbox"
                      checked={selected.includes(d.id)}
                      onChange={() => toggle(d.id)}
                      className="accent-primary"
                    />
                    <span className="truncate">{d.filename}</span>
                  </label>
                </li>
              ))}
            </ul>
          )}
          <button
            type="button"
            onClick={() => {
              onChange([]);
              setOpen(false);
            }}
            className="mt-1 w-full rounded-md py-1.5 text-[11px] text-muted hover:bg-elevated hover:text-fg"
          >
            Reset to all documents
          </button>
        </div>
      )}
    </div>
  );
}