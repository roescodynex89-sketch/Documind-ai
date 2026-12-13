import { StatusPill } from "@/components/shared/status-pill";
import type { DocumentStatus } from "@/lib/api/types";

const TONE: Record<
  DocumentStatus,
  "success" | "warning" | "error" | "muted"
> = {
  COMPLETED: "success",
  PROCESSING: "warning",
  PENDING: "muted",
  FAILED: "error",
};

export function DocumentStatusBadge({ status }: { status: DocumentStatus }) {
  return (
    <StatusPill tone={TONE[status]} dot={status === "PROCESSING"}>
      {status}
    </StatusPill>
  );
}