"use client";

import { useState } from "react";
import { ChatWindow } from "@/components/chat/chat-window";
import { ConversationSidebar } from "@/components/chat/conversation-sidebar";
import { RetrievedSourcesPanel } from "@/components/chat/retrieved-sources-panel";
import type { SourceCitation } from "@/lib/api/types";

export default function ChatPage() {
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [sources, setSources] = useState<SourceCitation[]>([]);
  const [retrieval, setRetrieval] = useState<
    { top_k: number; threshold: number; chunks_returned: number } | undefined
  >(undefined);
  const [key, setKey] = useState(0); // remount ChatWindow on "New"

  const handleNew = () => {
    setActiveConvId(null);
    setSources([]);
    setRetrieval(undefined);
    setKey((k) => k + 1);
  };

  return (
    <div className="-mx-4 -my-4 flex h-[calc(100vh-4rem)] md:-mx-6 md:-my-6 lg:-mx-8 lg:-my-8">
      {/* Left: conversation list */}
      <div className="hidden w-64 shrink-0 border-r border-border bg-sidebar/50 md:block">
        <ConversationSidebar
          activeId={activeConvId}
          onSelect={setActiveConvId}
          onNew={handleNew}
        />
      </div>

      {/* Center: chat */}
      <div className="flex min-w-0 flex-1 flex-col border-r border-border">
        <div className="border-b border-border px-4 py-3">
          <h2 className="text-sm font-semibold">AI Chat</h2>
          <p className="text-muted mt-0.5 text-xs">
            Grounded answers with page-level citations
          </p>
        </div>
        <ChatWindow
          key={key}
          activeConversationId={activeConvId}
          onSourcesChange={(s, r) => {
            setSources(s);
            setRetrieval(r);
          }}
        />
      </div>

      {/* Right: sources panel */}
      <div className="hidden w-80 shrink-0 xl:block">
        <RetrievedSourcesPanel sources={sources} retrieval={retrieval} />
      </div>
    </div>
  );
}