"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { MessageSquare, Trash2, Plus } from "lucide-react";
import { toast } from "sonner";
import {
  useConversations,
  useDeleteConversation,
} from "@/lib/api/queries";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { formatRelative } from "@/components/shared/format";
import { cn } from "@/lib/utils/cn";
import type { ConversationResponse } from "@/lib/api/types";

export function ConversationSidebar({
  activeId,
  onSelect,
  onNew,
}: {
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
}) {
  const query = useConversations();
  const del = useDeleteConversation();

  const handleDelete = async (
    e: React.MouseEvent,
    conv: ConversationResponse,
  ) => {
    e.stopPropagation();
    if (!confirm(`Delete conversation "${conv.title}"?`)) return;
    try {
      await del.mutateAsync(conv.id);
      if (activeId === conv.id) onNew();
      toast.success("Conversation deleted");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Delete failed");
    }
  };

  return (
    <div className="flex h-full flex-col">
      <div className="border-b border-border p-3">
        <button
          type="button"
          onClick={onNew}
          className="inline-flex w-full items-center justify-center gap-1.5 rounded-md bg-primary px-3 py-2 text-xs font-medium text-white hover:bg-[#A78BFA]"
        >
          <Plus className="h-3.5 w-3.5" />
          New conversation
        </button>
      </div>
      <div className="flex-1 overflow-y-auto p-2">
        <QueryBoundary
          query={query}
          skeleton={
            <div className="space-y-2">
              {[0, 1, 2].map((i) => (
                <div
                  key={i}
                  className="h-14 animate-pulse rounded-lg bg-elevated"
                />
              ))}
            </div>
          }
          errorTitle="Couldn't load conversations"
        >
          {(data) =>
            data.conversations.length === 0 ? (
              <p className="px-2 py-6 text-center text-[11px] text-muted">
                No conversations yet.
              </p>
            ) : (
              <ul className="space-y-1">
                {data.conversations.map((c) => (
                  <li key={c.id}>
                    <div
                      className={cn(
                        "group flex items-start gap-2 rounded-md p-2 cursor-pointer transition",
                        activeId === c.id
                          ? "bg-primary/10 text-fg"
                          : "hover:bg-elevated text-muted",
                      )}
                      onClick={() => onSelect(c.id)}
                    >
                      <MessageSquare className="mt-0.5 h-3 w-3 shrink-0" />
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-xs">{c.title}</p>
                        <p className="font-mono text-[10px] text-muted">
                          {formatRelative(c.updated_at)}
                        </p>
                      </div>
                      <button
                        type="button"
                        onClick={(e) => handleDelete(e, c)}
                        aria-label="Delete conversation"
                        className="opacity-0 transition group-hover:opacity-100 text-muted hover:text-error"
                      >
                        <Trash2 className="h-3 w-3" />
                      </button>
                    </div>
                  </li>
                ))}
              </ul>
            )
          }
        </QueryBoundary>
      </div>
    </div>
  );
}