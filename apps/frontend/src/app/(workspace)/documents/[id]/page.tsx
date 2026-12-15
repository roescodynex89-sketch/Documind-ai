"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { useDocument } from "@/lib/api/queries";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { DocumentDetailsDialog } from "@/components/documents/document-details-dialog";
import { Suspense, useState } from "react";

function DocumentDetailContent() {
  const params = useParams<{ id: string }>();
  const query = useDocument(params.id);
  const [open, setOpen] = useState(true);

  return (
    <>
      <QueryBoundary
        query={query}
        skeleton={<div className="surface-card h-48 animate-pulse" />}
        errorTitle="Couldn't load document"
      >
        {(doc) => (
          <>
            <p className="text-muted text-sm">
              Viewing <strong>{doc.filename}</strong> — open details below.
            </p>
            {open && (
              <DocumentDetailsDialog doc={doc} onClose={() => setOpen(false)} />
            )}
            {!open && (
              <button
                type="button"
                onClick={() => setOpen(true)}
                className="rounded-md border border-border bg-elevated px-3 py-1.5 text-xs hover:border-[#A78BFA]"
              >
                Reopen details
              </button>
            )}
          </>
        )}
      </QueryBoundary>
    </>
  );
}

export default function DocumentDetailPage() {
  return (
    <div className="space-y-4">
      <Link
        href="/documents"
        className="inline-flex items-center gap-1 text-xs text-muted hover:text-fg"
      >
        <ArrowLeft className="h-3 w-3" /> Back to documents
      </Link>
      <Suspense fallback={<div className="surface-card h-48 animate-pulse" />}>
        <DocumentDetailContent />
      </Suspense>
    </div>
  );
}