"use client";

import Link from "next/link";
import { ArrowRight, FileText } from "lucide-react";
import { useDemoOverview, useDemoQuestions } from "@/lib/api/queries";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { StatusPill } from "@/components/shared/status-pill";
import { formatBytes } from "@/components/shared/format";

export function LandingDemoPreview() {
  const overview = useDemoOverview();
  const questions = useDemoQuestions();

  return (
    <section id="demo" className="border-b border-border/60 px-4 py-20 sm:px-6">
      <div className="mx-auto max-w-6xl">
        <div className="mb-10 flex flex-wrap items-end justify-between gap-3">
          <div className="max-w-2xl">
            <p className="mb-2 font-mono text-[11px] uppercase tracking-widest text-accent">
              Live demo
            </p>
            <h2 className="text-3xl font-semibold tracking-tight sm:text-4xl">
              Explore a preloaded workspace
            </h2>
            <p className="mt-3 text-sm text-muted">
              Three sample documents are already ingested. Try the app
              immediately — no signup.
            </p>
          </div>
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 rounded-lg bg-[#8B5CF6] px-4 py-2 text-sm font-medium text-white transition hover:bg-[#A78BFA]"
          >
            Open Demo <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <QueryBoundary
            query={overview}
            skeleton={<div className="surface-card h-56 animate-pulse" />}
            errorTitle="Couldn't load demo documents"
          >
            {(data) => (
              <div className="surface-card space-y-3 p-5">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-semibold">Demo documents</h3>
                  <StatusPill tone="muted">
                    {data.total_documents} docs · {data.total_chunks} chunks
                  </StatusPill>
                </div>
                <ul className="space-y-2">
                  {data.documents.map((d) => (
                    <li
                      key={d.id}
                      className="flex items-center gap-2 rounded-lg bg-elevated px-3 py-2"
                    >
                      <FileText className="h-3.5 w-3.5 text-accent" />
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-xs font-medium">
                          {d.filename}
                        </p>
                        <p className="font-mono text-[10px] text-muted">
                          {d.file_type.toUpperCase()} ·{" "}
                          {formatBytes(d.file_size)} · {d.total_chunks} chunks
                        </p>
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </QueryBoundary>

          <QueryBoundary
            query={questions}
            skeleton={<div className="surface-card h-56 animate-pulse" />}
            errorTitle="Couldn't load suggested questions"
          >
            {(data) => (
              <div className="surface-card space-y-2 p-5">
                <h3 className="text-sm font-semibold">Try asking</h3>
                <ul className="space-y-2">
                  {data.questions.slice(0, 4).map((q) => (
                    <li
                      key={q.question}
                      className="rounded-lg border border-border bg-elevated px-3 py-2"
                    >
                      <p className="text-xs leading-relaxed">{q.question}</p>
                      <p className="mt-1 font-mono text-[10px] text-muted">
                        {q.document}
                      </p>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </QueryBoundary>
        </div>
      </div>
    </section>
  );
}