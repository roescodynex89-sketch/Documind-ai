"use client";

import { useMemo, useState } from "react";
import { useDocuments } from "@/lib/api/queries";
import { QueryBoundary } from "@/components/shared/query-boundary";
import type { DocumentResponse } from "@/lib/api/types";
import { DocumentTable } from "./document-table";
import { DocumentCard } from "./document-card";
import { DocumentsToolbar } from "./documents-toolbar";
import { DocumentDetailsDialog } from "./document-details-dialog";
import { DeleteDocumentDialog } from "./delete-document-dialog";

type Filter = "all" | "demo" | "upload";

export function DocumentsList() {
  const query = useDocuments();
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<Filter>("all");
  const [details, setDetails] = useState<DocumentResponse | null>(null);
  const [deleting, setDeleting] = useState<DocumentResponse | null>(null);

  const filtered = useMemo(() => {
    const docs = query.data?.documents ?? [];
    return docs.filter((d) => {
      if (filter === "demo" && d.document_type !== "DEMO") return false;
      if (filter === "upload" && d.document_type !== "UPLOAD") return false;
      if (search && !d.filename.toLowerCase().includes(search.toLowerCase()))
        return false;
      return true;
    });
  }, [query.data, filter, search]);

  return (
    <div className="space-y-4">
      <DocumentsToolbar
        query={search}
        onQueryChange={setSearch}
        filter={filter}
        onFilterChange={setFilter}
      />

      <QueryBoundary
        query={query}
        skeleton={
          <div className="space-y-2">
            {[0, 1, 2].map((i) => (
              <div
                key={i}
                className="surface-card h-16 animate-pulse"
              />
            ))}
          </div>
        }
        errorTitle="Couldn't load documents"
      >
        {() =>
          filtered.length === 0 ? (
            <div className="surface-card p-10 text-center">
              <p className="text-sm font-medium">No documents found</p>
              <p className="text-muted mt-1 text-xs">
                {search || filter !== "all"
                  ? "Try a different search or filter."
                  : "Upload your first PDF, DOCX, or TXT file above."}
              </p>
            </div>
          ) : (
            <>
              {/* Desktop */}
              <div className="hidden md:block">
                <DocumentTable
                  documents={filtered}
                  onDetails={setDetails}
                  onDelete={setDeleting}
                />
              </div>
              {/* Mobile */}
              <div className="space-y-2 md:hidden">
                {filtered.map((d) => (
                  <DocumentCard
                    key={d.id}
                    doc={d}
                    onDetails={() => setDetails(d)}
                    onDelete={() => setDeleting(d)}
                  />
                ))}
              </div>
            </>
          )
        }
      </QueryBoundary>

      {details && (
        <DocumentDetailsDialog
          doc={details}
          onClose={() => setDetails(null)}
        />
      )}
      {deleting && (
        <DeleteDocumentDialog
          doc={deleting}
          onClose={() => setDeleting(null)}
        />
      )}
    </div>
  );
}