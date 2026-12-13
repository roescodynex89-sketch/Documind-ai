"use client";

import { Sparkles } from "lucide-react";
import { useDemoQuestions } from "@/lib/api/queries";

export function SuggestedPrompts({
  onPick,
}: {
  onPick: (question: string) => void;
}) {
  const query = useDemoQuestions();
  if (query.isPending || !query.data) return null;

  return (
    <div className="grid gap-2 sm:grid-cols-2">
      {query.data.questions.slice(0, 4).map((q) => (
        <button
          key={q.question}
          type="button"
          onClick={() => onPick(q.question)}
          className="surface-card flex items-start gap-2 p-3 text-left transition hover:border-primary/40"
        >
          <Sparkles className="mt-0.5 h-3.5 w-3.5 shrink-0 text-primary" />
          <div className="min-w-0">
            <p className="line-clamp-2 text-xs leading-relaxed">{q.question}</p>
            <p className="mt-1 font-mono text-[10px] text-muted">
              {q.document}
            </p>
          </div>
        </button>
      ))}
    </div>
  );
}