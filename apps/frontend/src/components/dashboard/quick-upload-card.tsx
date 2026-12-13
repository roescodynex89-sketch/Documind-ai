"use client";

import Link from "next/link";
import { UploadCloud, ArrowRight } from "lucide-react";

export function QuickUploadCard() {
  return (
    <div className="surface-card p-5">
      <div className="flex items-start justify-between">
        <div>
          <h3 className="text-sm font-semibold">Quick upload</h3>
          <p className="mt-1 text-xs text-muted">
            PDF, DOCX, or TXT · up to 20 MB
          </p>
        </div>
        <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary/10 text-primary">
          <UploadCloud className="h-4 w-4" />
        </span>
      </div>
      <Link
        href="/documents"
        className="mt-4 inline-flex w-full items-center justify-center gap-2 rounded-md bg-[#8B5CF6] px-3 py-2 text-xs font-medium text-white transition hover:bg-[#A78BFA]"
      >
        Upload a document <ArrowRight className="h-3.5 w-3.5" />
      </Link>
    </div>
  );
}