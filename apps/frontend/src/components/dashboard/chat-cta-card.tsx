import Link from "next/link";
import { MessageSquare, ArrowRight } from "lucide-react";

export function ChatCtaCard() {
  return (
    <Link
      href="/chat"
      className="group surface-card flex items-center gap-3 p-5 transition hover:border-primary/40"
    >
      <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
        <MessageSquare className="h-5 w-5 text-primary" />
      </span>
      <div className="min-w-0 flex-1">
        <p className="text-sm font-semibold">Ask the AI</p>
        <p className="mt-0.5 text-xs text-muted">
          Get cited answers from your documents
        </p>
      </div>
      <ArrowRight className="h-4 w-4 text-muted transition group-hover:translate-x-0.5 group-hover:text-primary" />
    </Link>
  );
}