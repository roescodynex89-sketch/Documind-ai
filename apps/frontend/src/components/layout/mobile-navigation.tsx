"use client";

import { useEffect, useRef } from "react";
import { X } from "lucide-react";
import { AppSidebar } from "./app-sidebar";

interface MobileNavigationProps {
  open: boolean;
  onClose: () => void;
}

export function MobileNavigation({ open, onClose }: MobileNavigationProps) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (open && !el.open) el.showModal();
    else if (!open && el.open) el.close();
  }, [open]);

  return (
    <dialog
      ref={ref}
      onClose={onClose}
      onClick={(e) => {
        if (e.target === ref.current) onClose();
      }}
      className="m-0 h-full max-h-none w-full max-w-sm bg-transparent p-0 backdrop:bg-black/60 backdrop:backdrop-blur-sm"
    >
      <div className="flex h-full">
        <div className="relative h-full">
          <button
            type="button"
            onClick={onClose}
            aria-label="Close navigation"
            className="absolute right-2 top-2 z-10 flex h-8 w-8 items-center justify-center rounded-lg text-muted hover:bg-elevated hover:text-fg"
          >
            <X className="h-4 w-4" />
          </button>
          <AppSidebar onNavigate={onClose} />
        </div>
        <button
          type="button"
          aria-label="Close"
          onClick={onClose}
          className="flex-1"
        />
      </div>
    </dialog>
  );
}