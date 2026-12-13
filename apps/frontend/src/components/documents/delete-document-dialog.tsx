"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { toast } from "sonner";
import { Trash2, Loader2 } from "lucide-react";
import { apiRequest, ApiError } from "@/lib/api/client";
import type { DocumentResponse } from "@/lib/api/types";

export function DeleteDocumentDialog({
  doc,
  onClose,
}: {
  doc: DocumentResponse;
  onClose: () => void;
}) {
  const qc = useQueryClient();
  const [confirm, setConfirm] = useState("");

  const mutation = useMutation({
    mutationFn: () =>
      apiRequest<void>(`/api/v1/documents/${doc.id}`, { method: "DELETE" }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["documents"] });
      qc.invalidateQueries({ queryKey: ["demo-overview"] });
      toast.success(`Deleted ${doc.filename}`);
      onClose();
    },
    onError: (err: unknown) => {
      toast.error(err instanceof ApiError ? err.message : "Delete failed");
    },
  });

  const canConfirm = confirm.trim() === doc.filename;

  return (
    <div
      role="dialog"
      aria-modal="true"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="surface-card w-full max-w-md space-y-4 p-6"
      >
        <div className="flex items-start gap-3">
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-error/10">
            <Trash2 className="h-4 w-4 text-error" />
          </span>
          <div className="flex-1">
            <h2 className="text-base font-semibold">Delete document?</h2>
            <p className="text-muted mt-1 text-xs">
              This permanently deletes <strong>{doc.filename}</strong> and its
              chunks. This cannot be undone.
            </p>
          </div>
        </div>

        <label className="block space-y-1">
          <span className="text-xs text-muted">
            Type the filename to confirm:
          </span>
          <input
            type="text"
            value={confirm}
            onChange={(e) => setConfirm(e.target.value)}
            className="w-full rounded-md border border-border bg-elevated px-3 py-2 text-sm font-mono focus:border-primary focus:outline-none"
            placeholder={doc.filename}
            autoComplete="off"
          />
        </label>

        <div className="flex justify-end gap-2 pt-1">
          <button
            type="button"
            onClick={onClose}
            className="rounded-md border border-border bg-elevated px-3 py-1.5 text-xs hover:border-[#A78BFA]"
          >
            Cancel
          </button>
          <button
            type="button"
            disabled={!canConfirm || mutation.isPending}
            onClick={() => mutation.mutate()}
            className="inline-flex items-center gap-1.5 rounded-md bg-error px-3 py-1.5 text-xs font-medium text-white disabled:opacity-40"
          >
            {mutation.isPending && (
              <Loader2 className="h-3 w-3 animate-spin" />
            )}
            Delete
          </button>
        </div>
      </div>
    </div>
  );
}