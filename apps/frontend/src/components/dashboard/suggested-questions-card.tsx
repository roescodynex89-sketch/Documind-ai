"use client";

import Link from "next/link";
import { MessageSquare, ArrowRight } from "lucide-react";
import { useDemoQuestions } from "@/lib/api/queries";
import { QueryBoundary } from "@/components/shared/query-boundary";

export function SuggestedQuestionsCard() {
  const query = useDemoQuestions();

  return (
    <div className="surface-card">
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <h3 className="text-sm font-semibold">Suggested questions</h3>
        <Link
          href="/chat"
          className="text-xs text-muted hover:text-fg inline-flex items-center gap-1"
        >
          Open chat <ArrowRight className="h-3 w-3" />
        </Link>
      </div>

      <QueryBoundary
        query={query}
        skeleton={
          <div className="space-y-2 p-4">
            {[0, 1, 2].map((i) => (
              <div
                key={i}
                className="h-10 animate-pulse rounded-lg bg-elevated"
              />
            ))}
          </div>
        }
        errorTitle="Couldn't load questions"
      >
        {(data) => (
          <ul className="divide-y divide-border">
            {data.questions.slice(0, 4).map((q) => (
              <li key={q.question}>
                <Link
                  href={`/chat?q=${encodeURIComponent(q.question)}`}
                  className="flex items-start gap-2 px-4 py-3 hover:bg-elevated/50"
                >
                  <MessageSquare className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent" />
                  <div className="min-w-0">
                    <p className="text-xs leading-relaxed">{q.question}</p>
                    <p className="mt-0.5 font-mono text-[10px] text-muted">
                      {q.document}
                    </p>
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </QueryBoundary>
    </div>
  );
}