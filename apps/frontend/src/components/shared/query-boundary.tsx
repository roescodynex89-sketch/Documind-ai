"use client";

import { useQuery } from "@tanstack/react-query";
import type { UseQueryResult } from "@tanstack/react-query";

interface Props<T> {
  query: UseQueryResult<T>;
  skeleton: React.ReactNode;
  errorTitle?: string;
  children: (data: T) => React.ReactNode;
}

export function QueryBoundary<T>({
  query,
  skeleton,
  errorTitle = "Couldn't load data",
  children,
}: Props<T>) {
  if (query.isPending) return <>{skeleton}</>;
  if (query.isError) {
    return (
      <div className="surface-card p-6 text-sm">
        <p className="font-medium text-error">{errorTitle}</p>
        <p className="text-muted mt-1">
          {query.error instanceof Error
            ? query.error.message
            : "Unknown error"}
        </p>
        <button
          onClick={() => query.refetch()}
          className="mt-3 rounded-md border border-border bg-elevated px-3 py-1.5 text-xs hover:border-[#A78BFA]"
        >
          Retry
        </button>
      </div>
    );
  }
  return <>{children(query.data)}</>;
}