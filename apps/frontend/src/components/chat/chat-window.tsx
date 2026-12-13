"use client";

import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";
import { useConversation, useSendChat } from "@/lib/api/queries";
import { ApiError } from "@/lib/api/client";
import type { LocalMessage } from "@/types/chat";
import type { SourceCitation } from "@/lib/api/types";
import { ChatMessage } from "./chat-message";
import { ChatInput } from "./chat-input";
import { EmptyChatState } from "./empty-chat-state";
import { DocumentSelector } from "./document-selector";

const NOT_FOUND =
  "I couldn't find sufficient information in the available documents to answer this question.";

export function ChatWindow({
  onSourcesChange,
  activeConversationId,
}: {
  onSourcesChange?: (
    sources: SourceCitation[],
    retrieval?: { top_k: number; threshold: number; chunks_returned: number },
  ) => void;
  activeConversationId?: string | null;
}) {
  const [messages, setMessages] = useState<LocalMessage[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [selectedDocs, setSelectedDocs] = useState<string[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);
  const sendMutation = useSendChat();

  // Hydrate messages when an existing conversation is selected
  const detail = useConversation(activeConversationId ?? undefined);
  useEffect(() => {
    if (!detail.data) return;
    setConversationId(detail.data.id);
    setMessages(
      detail.data.messages.map((m) => ({
        id: m.id,
        role: m.role,
        content: m.content,
        sources: m.sources,
        createdAt: m.created_at,
        status: "done",
      })),
    );
    const lastAssistant = [...detail.data.messages]
      .reverse()
      .find((m) => m.role === "assistant");
    if (lastAssistant) {
      onSourcesChange?.(lastAssistant.sources, undefined);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [detail.data?.id]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages.length]);

  const handleSend = async (question: string) => {
    const userMsg: LocalMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: question,
      sources: [],
      createdAt: new Date().toISOString(),
      status: "done",
    };
    setMessages((prev) => [...prev, userMsg]);

    try {
      const res = await sendMutation.mutateAsync({
        question,
        conversation_id: conversationId,
        document_ids: selectedDocs.length > 0 ? selectedDocs : null,
      });
      setConversationId(res.conversation_id);

      const assistantMsg: LocalMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: res.found ? res.answer : NOT_FOUND,
        sources: res.sources,
        createdAt: new Date().toISOString(),
        status: res.found ? "done" : "error",
      };
      setMessages((prev) => [...prev, assistantMsg]);
      onSourcesChange?.(res.sources, res.retrieval);
    } catch (err) {
      const message =
        err instanceof ApiError ? err.message : "Something went wrong.";
      toast.error(message);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: message,
          sources: [],
          createdAt: new Date().toISOString(),
          status: "error",
        },
      ]);
    }
  };

  const handleNew = () => {
    setMessages([]);
    setConversationId(null);
    onSourcesChange?.([], undefined);
  };

  return (
    <div className="flex h-full flex-col">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border px-4 py-2.5">
        <div className="flex items-center gap-2">
          <DocumentSelector
            selected={selectedDocs}
            onChange={setSelectedDocs}
          />
        </div>
        {messages.length > 0 && (
          <button
            type="button"
            onClick={handleNew}
            className="rounded-md border border-border bg-elevated px-3 py-1.5 text-xs text-muted hover:text-fg"
          >
            New conversation
          </button>
        )}
      </div>

      <div className="flex-1 overflow-y-auto px-4 py-4">
        {messages.length === 0 ? (
          <EmptyChatState onPick={handleSend} />
        ) : (
          <div className="mx-auto max-w-3xl space-y-4">
            {messages.map((m) => (
              <ChatMessage key={m.id} message={m} />
            ))}
            {sendMutation.isPending && (
              <div className="flex items-center gap-2 text-xs text-muted">
                <span className="h-2 w-2 animate-pulse rounded-full bg-primary" />
                Searching documents…
              </div>
            )}
            <div ref={bottomRef} />
          </div>
        )}
      </div>

      <div className="border-t border-border px-4 py-3">
        <div className="mx-auto max-w-3xl">
          <ChatInput onSend={handleSend} isSending={sendMutation.isPending} />
        </div>
      </div>
    </div>
  );
}