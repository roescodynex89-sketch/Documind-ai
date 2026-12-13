import type { SourceCitation } from "@/lib/api/types";

export interface LocalMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources: SourceCitation[];
  createdAt: string;
  /** Optional state for optimistic rendering */
  status?: "sending" | "done" | "error";
}