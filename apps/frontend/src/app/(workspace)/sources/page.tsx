import { SourcesExplorer } from "@/components/sources/sources-explorer";

export const metadata = { title: "Sources" };

export default function SourcesPage() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">
          Source Explorer
        </h2>
        <p className="text-muted mt-1 text-sm">
          Inspect the chunks that power retrieval. Click a chunk to view its
          extracted content, page reference, and metadata.
        </p>
      </div>
      <SourcesExplorer />
    </div>
  );
}