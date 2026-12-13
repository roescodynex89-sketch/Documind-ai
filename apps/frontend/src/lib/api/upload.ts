import { ApiError } from "./client";
import type { ApiErrorBody, DocumentResponse } from "./types";

const BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ?? "http://localhost:8000";

function readCsrf(): string {
  if (typeof document === "undefined") return "";
  const m = document.cookie.match(/(?:^|;\s*)documind_csrf=([^;]+)/);
  return m ? decodeURIComponent(m[1]) : "";
}

export interface UploadHandlers {
  onProgress?: (percent: number) => void;
  signal?: AbortSignal;
}

export function uploadDocument(
  file: File,
  { onProgress, signal }: UploadHandlers = {},
): Promise<DocumentResponse> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${BASE}/api/v1/documents/upload`);
    xhr.withCredentials = true;
    xhr.setRequestHeader("X-CSRF-Token", readCsrf());

    if (onProgress) {
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) {
          onProgress(Math.round((e.loaded / e.total) * 100));
        }
      };
    }

    xhr.onload = () => {
      let payload: unknown;
      try {
        payload = JSON.parse(xhr.responseText);
      } catch {
        payload = null;
      }
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(payload as DocumentResponse);
      } else {
        const e = payload as ApiErrorBody | null;
        reject(
          new ApiError(
            xhr.status,
            e?.error?.code ?? "HTTP_ERROR",
            e?.error?.message ?? `Upload failed (${xhr.status})`,
            e?.error?.details,
          ),
        );
      }
    };

    xhr.onerror = () =>
      reject(new ApiError(0, "NETWORK_ERROR", "Network error during upload"));
    xhr.onabort = () =>
      reject(new ApiError(0, "ABORTED", "Upload cancelled"));

    if (signal) {
      signal.addEventListener("abort", () => xhr.abort());
    }

    const fd = new FormData();
    fd.append("file", file);
    xhr.send(fd);
  });
}