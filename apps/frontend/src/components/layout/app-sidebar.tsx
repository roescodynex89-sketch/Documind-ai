"use client";

import { Suspense } from "react";
import Link from "next/link";
import { Sparkles, Cpu } from "lucide-react";
import { cn } from "@/lib/utils/cn";
import { WORKSPACE_NAV } from "@/lib/constants/nav";
import { useActiveRoute } from "@/lib/hooks/use-active-route";
import { StatusPill } from "@/components/shared/status-pill";

interface AppSidebarProps {
  className?: string;
  onNavigate?: () => void;
}

export function AppSidebar({ className, onNavigate }: AppSidebarProps) {
  return (
    <aside
      className={cn(
        "flex h-full w-64 shrink-0 flex-col border-r border-border bg-sidebar",
        className,
      )}
    >
      {/* Brand */}
      <div className="flex h-16 items-center gap-2 border-b border-border px-5">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-[#8B5CF6] to-[#38BDF8]">
          <Sparkles className="h-4 w-4 text-white" />
        </div>
        <div className="flex flex-col">
          <span className="text-sm font-semibold tracking-tight">
            DocuMind AI
          </span>
          <span className="text-[10px] font-mono uppercase tracking-wider text-muted">
            Knowledge Space
          </span>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 space-y-1 overflow-y-auto p-3">
        <p className="px-2 pb-2 pt-1 font-mono text-[10px] uppercase tracking-wider text-muted">
          Workspace
        </p>
        <Suspense
          fallback={
            <div className="space-y-1">
              {WORKSPACE_NAV.map((item) => (
                <div
                  key={item.href}
                  className="h-9 w-full rounded-lg bg-elevated/40"
                />
              ))}
            </div>
          }
        >
          {WORKSPACE_NAV.map((item) => (
            <SidebarLink
              key={item.href}
              href={item.href}
              label={item.label}
              icon={item.icon}
              onNavigate={onNavigate}
            />
          ))}
        </Suspense>
      </nav>

      {/* Footer */}
      <div className="space-y-2 border-t border-border p-3">
        <div className="flex items-center justify-between rounded-lg bg-elevated px-3 py-2">
          <div className="flex items-center gap-2">
            <Cpu className="h-3.5 w-3.5 text-accent" />
            <span className="text-xs font-medium">AI Engine</span>
          </div>
          <StatusPill tone="success" dot>
            Ready
          </StatusPill>
        </div>
        <div className="flex items-center justify-between px-3">
          <StatusPill tone="accent">Demo Workspace</StatusPill>
          <span className="font-mono text-[10px] text-muted">v0.1.0</span>
        </div>
      </div>
    </aside>
  );
}

function SidebarLink({
  href,
  label,
  icon: Icon,
  onNavigate,
}: {
  href: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  onNavigate?: () => void;
}) {
  const active = useActiveRoute(href);
  return (
    <Link
      href={href}
      onClick={onNavigate}
      className={cn(
        "group flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors",
        active
          ? "bg-primary/10 text-fg"
          : "text-muted hover:bg-elevated hover:text-fg",
      )}
    >
      <Icon
        className={cn(
          "h-4 w-4 shrink-0 transition-colors",
          active ? "text-primary" : "text-muted group-hover:text-fg",
        )}
      />
      <span className="font-medium">{label}</span>
      {active && (
        <span className="ml-auto h-1.5 w-1.5 rounded-full bg-primary" />
      )}
    </Link>
  );
}