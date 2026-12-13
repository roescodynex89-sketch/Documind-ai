"use client";

import { UploadCloud, X, Loader2 } from "lucide-react";
import { useCallback, useRef, useState } from "react";
import { useUpload } from "@/lib/hooks/use-upload";
import { cn } from "@/lib/utils/cn";

const ACCEPT = ".pdf,.docx,.txt";
const MAX_MB = 20;

export function FileUploader() {
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const { upload, progress, isUploading, cancel } = useUpload();

  const handleFiles = useCallback(
    async (files: FileList | null) => {
      if (!files || files.length === 0) return;
      // Upload one at a time; backend rate limit is 5/min
      for (const file of Array.from(files)) {
        if (!ACCEPT.split(",").some((ext) => file.name.toLowerCase().endsWith(ext))) {
          // let backend reject definitively — client check just filters obvious cases
          continue;
        }
        if (file.size > MAX_MB * 1024 * 1024) {
          continue;
        }
        try {
          await upload(file);
        } catch {
          /* toast already shown */
        }
      }
    },
    [upload],
  );

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    void handleFiles(e.dataTransfer.files);
  };

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      onClick={() => !isUploading && inputRef.current?.click()}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") inputRef.current?.click();
      }}
      className={cn(
        "surface-card relative cursor-pointer p-8 text-center transition",
        dragging && "border-primary/60 bg-primary/5",
        isUploading && "cursor-wait",
      )}
    >
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPT}
        multiple
        className="hidden"
        onChange={(e) => void handleFiles(e.target.files)}
      />

      {isUploading ? (
        <div className="mx-auto max-w-md space-y-3">
          <Loader2 className="mx-auto h-8 w-8 animate-spin text-primary" />
          <p className="text-sm font-medium">Uploading… {progress}%</p>
          <div className="h-1.5 overflow-hidden rounded-full bg-elevated">
            <div
              className="h-full bg-primary transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              cancel();
            }}
            className="text-xs text-muted hover:text-error inline-flex items-center gap-1"
          >
            <X className="h-3 w-3" /> Cancel
          </button>
        </div>
      ) : (
        <>
          <span className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10">
            <UploadCloud className="h-5 w-5 text-primary" />
          </span>
          <p className="text-sm font-medium">
            Drop files here, or click to browse
          </p>
          <p className="text-muted mt-1 text-xs">
            PDF, DOCX, or TXT · up to {MAX_MB} MB each
          </p>
        </>
      )}
    </div>
  );
}