"use client";

import { useEffect, useState } from "react";
import { Layers } from "lucide-react";
import {
  useDocuments,
  useDocumentSources,
  type SourceChunk,
} from "@/lib/api/queries";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { DocumentFilter } from "./document-filter";
import { SourceCard } from "./source-card";
import { ChunkInspector } from "./chunk-inspector";
import { StatusPill } from "@/components/shared/status-pill";

export function SourcesExplorer() {
  const docsQuery = useDocuments();
  const [selectedDocId, setSelectedDocId] = useState<string | null>(null);
  const [selectedChunkId, setSelectedChunkId] = useState<string | null>(null);

  // Default to first document when list loads
  useEffect(() => {
    if (!selectedDocId && docsQuery.data?.documents.length) {
      const firstCompleted = docsQuery.data.documents.find(
        (d) => d.status === "COMPLETED",
      );
      if (firstCompleted) setSelectedDocId(firstCompleted.id);
    }
  }, [docsQuery.data, selectedDocId]);

  const sourcesQuery = useDocumentSources(selectedDocId ?? undefined);
  const selectedChunk =
    sourcesQuery.data?.chunks.find((c) => c.chunk_id === selectedChunkId) ??
    null;

  return (
    <div className="space-y-4">
      <QueryBoundary
        query={docsQuery}
        skeleton={<div className="h-10 w-72 animate-pulse rounded-lg bg-elevated" />}
        errorTitle="Couldn't load documents"
      >
        {(data) =>
          data.documents.length === 0 ? (
            <div className="surface-card p-10 text-center text-sm text-muted">
              No documents available.{" "}
              <a
                href="/documents"
                className="text-primary hover:underline"
              >
                Upload one
              </a>{" "}
              to inspect its sources.
            </div>
          ) : (
            <div className="flex flex-wrap items-center gap-3">
              <DocumentFilter
                documents={data.documents}
                selectedId={selectedDocId}
                onChange={(id) => {
                  setSelectedDocId(id);
                  setSelectedChunkId(null);
                }}
              />
              {sourcesQuery.data && (
                <StatusPill tone="muted">
                  {sourcesQuery.data.total_chunks} chunks
                </StatusPill>
              )}
            </div>
          )
        }
      </QueryBoundary>

      {selectedDocId && (
        <QueryBoundary
          query={sourcesQuery}
          skeleton={<div className="surface-card h-96 animate-pulse" />}
          errorTitle="Couldn't load sources"
        >
          {(data) => (
            <div className="grid gap-4 lg:grid-cols-2">
              <div className="space-y-2">
                <div className="flex items-center gap-2 px-1">
                  <Layers className="h-3.5 w-3.5 text-accent" />
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-muted">
                    Chunks ({data.chunks.length})
                  </h3>
                </div>
                {data.chunks.length === 0 ? (
                  <div className="surface-card p-6 text-center text-xs text-muted">
                    No chunks available for this document.
                  </div>
                ) : (
                  <div className="max-h-[70vh] space-y-2 overflow-y-auto pr-1">
                    {data.chunks.map((c: SourceChunk) => (
                      <SourceCard
                        key={c.chunk_id}
                        chunk={c}
                        active={selectedChunkId === c.chunk_id}
                        onClick={() => setSelectedChunkId(c.chunk_id)}
                      />
                    ))}
                  </div>
                )}
              </div>
              <div className="max-h-[70vh]">
                <ChunkInspector
                  chunk={selectedChunk}
                  filename={data.filename}
                  fileType={data.file_type}
                />
              </div>
            </div>
          )}
        </QueryBoundary>
      )}
    </div>
  );
}