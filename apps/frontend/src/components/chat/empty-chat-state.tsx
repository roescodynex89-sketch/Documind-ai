import { Sparkles } from "lucide-react";
import { SuggestedPrompts } from "./suggested-prompts";

export function EmptyChatState({
  onPick,
}: {
  onPick: (question: string) => void;
}) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center px-4 py-12 text-center">
      <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10">
        <Sparkles className="h-5 w-5 text-primary" />
      </div>
      <h3 className="text-lg font-semibold">
        Ask anything about your documents
      </h3>
      <p className="text-muted mt-1 max-w-md text-xs">
        Questions are answered using only the documents visible to you, with
        page-level citations. If the answer isn't in the documents, we'll tell
        you.
      </p>
      <div className="mt-6 w-full max-w-xl">
        <p className="mb-2 font-mono text-[10px] uppercase tracking-wider text-muted">
          Try asking
        </p>
        <SuggestedPrompts onPick={onPick} />
      </div>
    </div>
  );
}