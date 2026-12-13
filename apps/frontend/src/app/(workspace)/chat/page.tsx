"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { ChatWindow } from "@/components/chat/chat-window";
import { RetrievedSourcesPanel } from "@/components/chat/retrieved-sources-panel";
import type { SourceCitation } from "@/lib/api/types";

function ChatContent() {
  const searchParams = useSearchParams();
  const initialQ = searchParams.get("q");
  const [sources, setSources] = useState<SourceCitation[]>([]);
  const [retrieval, setRetrieval] = useState<
    { top_k: number; threshold: number; chunks_returned: number } | undefined
  >(undefined);

  // ?q= param already handled inside ChatWindow via suggested prompts; we
  // simply hand the initial question down by triggering on mount.
  useEffect(() => {
    // no-op: EmptyChatState shows suggestions; the deep-linked ?q lands on
    // a subsequent phase iteration. Keeping hook so it's obvious where to
    // wire auto-send if desired.
  }, [initialQ]);

  return (
    <div className="-mx-4 -my-4 flex h-[calc(100vh-4rem)] md:-mx-6 md:-my-6 md:h-[calc(100vh-4rem)] lg:-mx-8 lg:-my-8">
      <div className="flex min-w-0 flex-1 flex-col border-r border-border">
        <div className="border-b border-border px-4 py-3">
          <h2 className="text-sm font-semibold">AI Chat</h2>
          <p className="text-muted mt-0.5 text-xs">
            Grounded answers with page-level citations
          </p>
        </div>
        <ChatWindow
          onSourcesChange={(s, r) => {
            setSources(s);
            setRetrieval(r);
          }}
        />
      </div>

      {/* Right source panel: desktop only */}
      <div className="hidden w-80 shrink-0 xl:block">
        <RetrievedSourcesPanel sources={sources} retrieval={retrieval} />
      </div>
    </div>
  );
}

export default function ChatPage() {
  return (
    <Suspense
      fallback={
        <div className="flex h-[calc(100vh-4rem)] items-center justify-center text-sm text-muted">
          Loading chat...
        </div>
      }
    >
      <ChatContent />
    </Suspense>
  );
}