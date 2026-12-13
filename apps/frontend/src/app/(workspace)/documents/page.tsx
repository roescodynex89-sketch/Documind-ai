import { FileUploader } from "@/components/documents/file-uploader";
import { DocumentsList } from "@/components/documents/documents-list";
import { StatusPill } from "@/components/shared/status-pill";

export const metadata = { title: "Documents" };

export default function DocumentsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">Documents</h2>
        <p className="text-muted mt-1 text-sm">
          Upload, inspect, and manage your knowledge base.
        </p>
      </div>

      <FileUploader />

      <div className="flex items-start gap-2 rounded-lg border border-border bg-elevated/50 p-3 text-xs text-muted">
        <StatusPill tone="accent" className="shrink-0">
          Heads up
        </StatusPill>
        <p>
          Uploaded documents belong to this browser session only. They are not
          tied to a login account and are visible only from this browser.
          Demo documents are shared and cannot be deleted.
        </p>
      </div>

      <DocumentsList />
    </div>
  );
}