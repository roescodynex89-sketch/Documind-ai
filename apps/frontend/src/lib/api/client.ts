import type { ApiErrorBody } from "./types";

const BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public details?: Record<string, unknown>,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

function readCsrf(): string {
  if (typeof document === "undefined") return "";
  const m = document.cookie.match(/(?:^|;\s*)documind_csrf=([^;]+)/);
  return m ? decodeURIComponent(m[1]) : "";
}

interface RequestOptions extends Omit<RequestInit, "body"> {
  json?: unknown;
  body?: BodyInit;
  /** Attach X-CSRF-Token (default: true for non-GET). */
  csrf?: boolean;
}

export async function apiRequest<T>(
  path: string,
  opts: RequestOptions = {},
): Promise<T> {
  const method = (opts.method ?? "GET").toUpperCase();
  const needsCsrf = opts.csrf ?? !["GET", "HEAD", "OPTIONS"].includes(method);

  const headers = new Headers(opts.headers);
  if (opts.json !== undefined) {
    headers.set("Content-Type", "application/json");
  }
  if (needsCsrf) {
    const csrf = readCsrf();
    if (csrf) headers.set("X-CSRF-Token", csrf);
  }

  const body =
    opts.json !== undefined ? JSON.stringify(opts.json) : opts.body;

  const res = await fetch(`${BASE}${path}`, {
    ...opts,
    method,
    headers,
    body,
    credentials: "include",
    cache: "no-store",
  });

  if (res.status === 204) return undefined as T;

  if (!res.ok) {
    let payload: ApiErrorBody | null = null;
    try {
      payload = (await res.json()) as ApiErrorBody;
    } catch {
      /* non-JSON */
    }
    const code = payload?.error?.code ?? "HTTP_ERROR";
    const message =
      payload?.error?.message ?? `${res.status} ${res.statusText}`;
    throw new ApiError(res.status, code, message, payload?.error?.details);
  }

  return (await res.json()) as T;
}

export const apiBase = BASE;