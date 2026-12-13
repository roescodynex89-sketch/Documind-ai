"use client";

import { useState, type FormEvent, type KeyboardEvent } from "react";
import { Send, Loader2, CornerDownLeft } from "lucide-react";

export function ChatInput({
  onSend,
  disabled,
  isSending,
}: {
  onSend: (question: string) => void;
  disabled?: boolean;
  isSending?: boolean;
}) {
  const [value, setValue] = useState("");

  const submit = () => {
    const q = value.trim();
    if (!q || disabled || isSending) return;
    onSend(q);
    setValue("");
  };

  const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  return (
    <form
      onSubmit={(e: FormEvent) => {
        e.preventDefault();
        submit();
      }}
      className="surface-card flex items-end gap-2 p-2"
    >
      <textarea
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={onKeyDown}
        rows={1}
        placeholder="Ask a question about your documents…"
        disabled={disabled}
        className="max-h-40 min-h-9 flex-1 resize-none bg-transparent px-2 py-1.5 text-sm placeholder:text-muted focus:outline-none disabled:opacity-60"
      />
      <button
        type="submit"
        disabled={disabled || isSending || !value.trim()}
        className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-primary text-white transition hover:bg-[#A78BFA] disabled:opacity-40"
        aria-label="Send question"
      >
        {isSending ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          <Send className="h-4 w-4" />
        )}
      </button>
      <p className="hidden pb-1 pr-1 text-[10px] text-muted sm:block">
        <CornerDownLeft className="inline h-3 w-3" /> to send · Shift+Enter new
        line
      </p>
    </form>
  );
}