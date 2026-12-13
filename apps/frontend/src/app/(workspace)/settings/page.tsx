"use client";

import { useHealth, useDocuments } from "@/lib/api/queries";
import { StatusPill } from "@/components/shared/status-pill";
import {
  Cpu,
  Database,
  Layers,
  Sparkles,
  Workflow,
  FileText,
  Info,
} from "lucide-react";

export default function SettingsPage() {
  const health = useHealth();
  const docs = useDocuments();

  const totalChunks =
    docs.data?.documents.reduce((a, d) => a + d.total_chunks, 0) ?? 0;
  const totalDocs = docs.data?.total ?? 0;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">Settings</h2>
        <p className="text-muted mt-1 text-sm">
          Read-only configuration for this workspace. Values are supplied by
          the backend; nothing here is editable from the UI.
        </p>
      </div>

      <section>
        <SectionHeader title="AI Stack" />
        <div className="grid gap-3 md:grid-cols-2">
          <ConfigRow
            icon={Sparkles}
            label="Embedding model"
            value="gemini-embedding-001"
            hint="Output dimension: 1536 · RETRIEVAL_DOCUMENT / RETRIEVAL_QUERY"
          />
          <ConfigRow
            icon={Cpu}
            label="LLM provider"
            value="Google Gemini"
            hint="Chat model: gemini-2.0-flash"
          />
          <ConfigRow
            icon={Database}
            label="Vector database"
            value="Neon PostgreSQL + pgvector"
            hint="HNSW index · vector_cosine_ops"
          />
          <ConfigRow
            icon={Workflow}
            label="RAG workflow"
            value="LangGraph StateGraph"
            hint="validate → embed → retrieve → route → generate → validate"
          />
          <ConfigRow
            icon={Layers}
            label="RAG framework"
            value="LangChain"
            hint="RecursiveCharacterTextSplitter · chunk_size=1000 · overlap=150"
          />
          <ConfigRow
            icon={Info}
            label="Retrieval"
            value="top_k=5 · threshold=0.55"
            hint="Cosine similarity, higher = more relevant"
          />
        </div>
      </section>

      <section>
        <SectionHeader title="Backend Status" />
        <div className="surface-card p-4">
          <div className="grid gap-3 md:grid-cols-3">
            <Stat label="API" value={health.data?.status ?? "—"} />
            <Stat label="Database" value={health.data?.database ?? "—"} />
            <Stat label="Environment" value={health.data?.environment ?? "—"} />
          </div>
          <div className="mt-3 flex items-center gap-2 border-t border-border pt-3">
            <StatusPill
              tone={
                health.isPending
                  ? "muted"
                  : health.data?.database === "ok"
                    ? "success"
                    : "error"
              }
              dot
            >
              {health.isPending
                ? "Checking"
                : health.data?.database === "ok"
                  ? "Healthy"
                  : "Offline"}
            </StatusPill>
            <span className="font-mono text-[10px] text-muted">
              version {health.data?.version ?? "—"}
            </span>
          </div>
        </div>
      </section>

      <section>
        <SectionHeader title="Workspace" />
        <div className="surface-card p-4">
          <div className="grid gap-3 md:grid-cols-3">
            <Stat label="Total documents" value={String(totalDocs)} />
            <Stat label="Total chunks" value={String(totalChunks)} />
            <Stat label="Demo docs" value="3 (seeded)" />
          </div>
          <div className="mt-3 flex items-start gap-2 rounded-lg border border-border bg-elevated/50 p-3 text-xs text-muted">
            <FileText className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent" />
            <p>
              This is a <strong>shared demo workspace</strong>. No login, no
              accounts. Uploads belong to this browser session only. Demo
              documents are preloaded and cannot be deleted.
            </p>
          </div>
        </div>
      </section>

      <section>
        <SectionHeader title="Privacy & Security" />
        <div className="surface-card space-y-2 p-4 text-xs text-muted">
          <p>
            <strong className="text-fg">No account required.</strong> A signed,
            HTTP-only cookie identifies your anonymous session. Rotating it
            creates a new empty workspace.
          </p>
          <p>
            <strong className="text-fg">Documents stay on the backend.</strong>{" "}
            Uploads are stored server-side and never exposed cross-session.
            Embeddings are stored in Neon PostgreSQL.
          </p>
          <p>
            <strong className="text-fg">No API keys on the frontend.</strong>{" "}
            All Gemini calls happen server-side. The browser never sees a
            provider key.
          </p>
        </div>
      </section>
    </div>
  );
}

function SectionHeader({ title }: { title: string }) {
  return (
    <h3 className="mb-2 px-1 font-mono text-[10px] uppercase tracking-widest text-muted">
      {title}
    </h3>
  );
}

function ConfigRow({
  icon: Icon,
  label,
  value,
  hint,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  value: string;
  hint?: string;
}) {
  return (
    <div className="surface-card flex gap-3 p-4">
      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary/10">
        <Icon className="h-4 w-4 text-primary" />
      </span>
      <div className="min-w-0 flex-1">
        <p className="font-mono text-[10px] uppercase tracking-wider text-muted">
          {label}
        </p>
        <p className="mt-0.5 text-sm font-medium">{value}</p>
        {hint && <p className="mt-1 text-[11px] text-muted">{hint}</p>}
      </div>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="font-mono text-[10px] uppercase tracking-wider text-muted">
        {label}
      </p>
      <p className="mt-0.5 font-mono text-sm">{value}</p>
    </div>
  );
}