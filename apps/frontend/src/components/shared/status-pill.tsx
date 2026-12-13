import { cn } from "@/lib/utils/cn";

type Tone = "success" | "warning" | "error" | "muted" | "accent";

const toneClasses: Record<Tone, string> = {
  success: "bg-success/10 text-success border-success/30",
  warning: "bg-warning/10 text-warning border-warning/30",
  error: "bg-error/10 text-error border-error/30",
  muted: "bg-elevated text-muted border-border",
  accent: "bg-accent/10 text-accent border-accent/30",
};

export function StatusPill({
  tone = "muted",
  children,
  dot = false,
  className,
}: {
  tone?: Tone;
  children: React.ReactNode;
  dot?: boolean;
  className?: string;
}) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 font-mono text-[10px] font-medium uppercase tracking-wider",
        toneClasses[tone],
        className,
      )}
    >
      {dot && (
        <span
          className={cn(
            "h-1.5 w-1.5 rounded-full",
            tone === "success" && "bg-success",
            tone === "warning" && "bg-warning",
            tone === "error" && "bg-error",
            tone === "accent" && "bg-accent",
            tone === "muted" && "bg-muted",
          )}
        />
      )}
      {children}
    </span>
  );
}