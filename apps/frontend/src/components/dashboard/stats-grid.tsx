"use client";

import { FileText, Layers, Database, Cpu } from "lucide-react";
import { useDocuments } from "@/lib/api/queries";
import { useHealth } from "@/lib/api/queries";
import { StatCard } from "../dashboard/stat-card";
import { StatusPill } from "@/components/shared/status-pill";

export function StatsGrid() {
  const docs = useDocuments();
  const health = useHealth();

  const totalDocs = docs.data?.total ?? 0;
  const totalPages =
    docs.data?.documents.reduce((a, d) => a + d.total_pages, 0) ?? 0;
  const totalChunks =
    docs.data?.documents.reduce((a, d) => a + d.total_chunks, 0) ?? 0;

  const engineReady =
    health.data?.status === "ok" && health.data?.database === "ok";

  return (
    <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
      <StatCard
        label="Documents"
        value={docs.isPending ? "—" : totalDocs}
        icon={FileText}
        hint="Demo + your uploads"
        tone="primary"
      />
      <StatCard
        label="Pages"
        value={docs.isPending ? "—" : totalPages}
        icon={Layers}
        hint="Total extracted pages"
        tone="accent"
      />
      <StatCard
        label="Chunks"
        value={docs.isPending ? "—" : totalChunks}
        icon={Database}
        hint="Embedded vector chunks"
        tone="success"
      />
      <div className="surface-card p-4">
        <div className="flex items-start justify-between">
          <p className="font-mono text-[10px] uppercase tracking-wider text-muted">
            AI Engine
          </p>
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-warning/10 text-warning">
            <Cpu className="h-4 w-4" />
          </span>
        </div>
        <div className="mt-2 flex items-center gap-2">
          <StatusPill
            tone={
              health.isPending
                ? "muted"
                : engineReady
                  ? "success"
                  : "error"
            }
            dot
          >
            {health.isPending
              ? "Checking"
              : engineReady
                ? "Ready"
                : "Offline"}
          </StatusPill>
        </div>
        <p className="mt-2 font-mono text-[10px] text-muted">
          {health.data?.environment ?? "—"} · DB{" "}
          {health.data?.database ?? "—"}
        </p>
      </div>
    </div>
  );
}