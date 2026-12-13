"use client";

import { motion } from "framer-motion";
import { Sparkles, User, AlertCircle } from "lucide-react";
import type { LocalMessage } from "@/types/chat";
import { SourceCitationList } from "./source-citation";
import { cn } from "@/lib/utils/cn";

/** Simple markdown-ish renderer: bold, italic, inline code, code blocks, lists. */
function renderRich(text: string) {
  // Split by code blocks first
  const parts = text.split(/(```[\s\S]*?```)/g);
  return parts.map((part, i) => {
    if (part.startsWith("```") && part.endsWith("```")) {
      const inner = part.slice(3, -3).replace(/^\w+\n/, "");
      return (
        <pre
          key={i}
          className="my-2 overflow-x-auto rounded-lg border border-border bg-bg p-3 font-mono text-[11px] leading-relaxed"
        >
          <code>{inner}</code>
        </pre>
      );
    }
    return (
      <span key={i}>
        {part.split("\n").map((line, j) => (
          <span key={j}>
            {renderInline(line)}
            {j < part.split("\n").length - 1 && <br />}
          </span>
        ))}
      </span>
    );
  });
}

function renderInline(text: string) {
  // bold, italic, inline code
  const tokens = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g);
  return tokens.map((t, i) => {
    if (t.startsWith("**") && t.endsWith("**"))
      return (
        <strong key={i} className="font-semibold text-fg">
          {t.slice(2, -2)}
        </strong>
      );
    if (t.startsWith("*") && t.endsWith("*"))
      return (
        <em key={i} className="italic">
          {t.slice(1, -1)}
        </em>
      );
    if (t.startsWith("`") && t.endsWith("`"))
      return (
        <code
          key={i}
          className="rounded bg-elevated px-1 py-0.5 font-mono text-[11px]"
        >
          {t.slice(1, -1)}
        </code>
      );
    return <span key={i}>{t}</span>;
  });
}

export function ChatMessage({ message }: { message: LocalMessage }) {
  const isUser = message.role === "user";
  const isError = message.status === "error";

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className={cn("flex gap-3", isUser ? "flex-row-reverse" : "flex-row")}
    >
      <span
        className={cn(
          "flex h-7 w-7 shrink-0 items-center justify-center rounded-full",
          isUser
            ? "bg-elevated text-fg"
            : isError
              ? "bg-error/10 text-error"
              : "bg-primary/10 text-primary",
        )}
      >
        {isUser ? (
          <User className="h-3.5 w-3.5" />
        ) : isError ? (
          <AlertCircle className="h-3.5 w-3.5" />
        ) : (
          <Sparkles className="h-3.5 w-3.5" />
        )}
      </span>

      <div
        className={cn(
          "min-w-0 max-w-[80%] space-y-1",
          isUser && "text-right",
        )}
      >
        <div
          className={cn(
            "rounded-2xl px-4 py-2.5 text-sm leading-relaxed",
            isUser
              ? "bg-primary/15 text-fg"
              : isError
                ? "border border-error/30 bg-error/5 text-error"
                : "border border-border bg-elevated",
          )}
        >
          {isUser ? (
            message.content
          ) : (
            <div className="space-y-1 whitespace-normal">
              {renderRich(message.content)}
            </div>
          )}
        </div>

        {!isUser && message.sources.length > 0 && (
          <SourceCitationList citations={message.sources} />
        )}
      </div>
    </motion.div>
  );
}