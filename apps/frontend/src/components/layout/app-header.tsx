"use client";

import { Search, Menu, Command } from "lucide-react";
import { usePathname } from "next/navigation";
import { pageTitleFor } from "@/lib/constants/nav";
import { StatusPill } from "@/components/shared/status-pill";

interface AppHeaderProps {
  onOpenMobileNav: () => void;
}

export function AppHeader({ onOpenMobileNav }: AppHeaderProps) {
  const pathname = usePathname();
  const title = pageTitleFor(pathname);

  return (
    <header className="flex h-16 shrink-0 items-center gap-3 border-b border-border bg-bg/80 px-4 backdrop-blur-md md:px-6">
      {/* Mobile menu */}
      <button
        type="button"
        onClick={onOpenMobileNav}
        aria-label="Open navigation"
        className="flex h-9 w-9 items-center justify-center rounded-lg border border-border bg-elevated text-muted transition hover:text-fg md:hidden"
      >
        <Menu className="h-4 w-4" />
      </button>

      {/* Page title */}
      <div className="min-w-0 flex-1">
        <h1 className="truncate text-sm font-semibold tracking-tight">
          {title}
        </h1>
      </div>

      {/* Search (visual only in Phase 2) */}
      <div className="hidden items-center gap-2 rounded-lg border border-border bg-elevated px-3 py-1.5 md:flex">
        <Search className="h-3.5 w-3.5 text-muted" />
        <span className="text-xs text-muted">Search documents…</span>
        <kbd className="ml-2 flex items-center gap-0.5 rounded border border-border bg-card px-1.5 py-0.5 font-mono text-[10px] text-muted">
          <Command className="h-2.5 w-2.5" />K
        </kbd>
      </div>

      {/* Workspace badge */}
      <StatusPill tone="accent" className="hidden sm:inline-flex">
        Shared Demo
      </StatusPill>
    </header>
  );
}