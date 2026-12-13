"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRef, useState } from "react";
import { toast } from "sonner";
import { ApiError } from "@/lib/api/client";
import { uploadDocument } from "@/lib/api/upload";
import type { DocumentResponse } from "@/lib/api/types";

export function useUpload() {
  const qc = useQueryClient();
  const [progress, setProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  const mutation = useMutation({
    mutationFn: (file: File) => {
      abortRef.current = new AbortController();
      setIsUploading(true);
      setProgress(0);
      return uploadDocument(file, {
        onProgress: setProgress,
        signal: abortRef.current.signal,
      });
    },
    onSuccess: (doc: DocumentResponse) => {
      qc.invalidateQueries({ queryKey: ["documents"] });
      qc.invalidateQueries({ queryKey: ["demo-overview"] });
      if (doc.status === "FAILED") {
        toast.error(`Processing failed: ${doc.filename}`, {
          description: doc.error_message ?? undefined,
        });
      } else {
        toast.success(`Uploaded ${doc.filename}`, {
          description: `${doc.total_chunks} chunks indexed`,
        });
      }
    },
    onError: (err: unknown) => {
      if (err instanceof ApiError && err.code === "ABORTED") return;
      const msg =
        err instanceof ApiError ? err.message : "Upload failed";
      toast.error(msg);
    },
    onSettled: () => {
      setIsUploading(false);
      abortRef.current = null;
    },
  });

  return {
    upload: mutation.mutateAsync,
    progress,
    isUploading,
    cancel: () => abortRef.current?.abort(),
  };
}