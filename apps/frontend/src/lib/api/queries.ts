"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiRequest } from "./client";
import type {
  ChatResponse,
  ConversationDetailResponse,
  ConversationResponse,
  DemoOverviewResponse,
  DemoQuestionsResponse,
  DocumentListResponse,
  DocumentResponse,
  DocumentStatusResponse,
  HealthResponse,
} from "./types";

// ---------- Health ----------
export function useHealth() {
  return useQuery({
    queryKey: ["health"],
    queryFn: () => apiRequest<HealthResponse>("/api/v1/health"),
    refetchInterval: 30_000,
    staleTime: 15_000,
  });
}

// ---------- Documents ----------
export function useDocuments() {
  return useQuery({
    queryKey: ["documents"],
    queryFn: () =>
      apiRequest<DocumentListResponse>("/api/v1/documents"),
  });
}

export function useDocument(id: string | undefined) {
  return useQuery({
    queryKey: ["document", id],
    queryFn: () => apiRequest<DocumentResponse>(`/api/v1/documents/${id}`),
    enabled: !!id,
  });
}

export function useDocumentStatus(id: string | undefined) {
  return useQuery({
    queryKey: ["document-status", id],
    queryFn: () =>
      apiRequest<DocumentStatusResponse>(`/api/v1/documents/${id}/status`),
    enabled: !!id,
    refetchInterval: (q) => {
      const s = q.state.data?.status;
      return s === "PENDING" || s === "PROCESSING" ? 2000 : false;
    },
  });
}

// ---------- Demo ----------
export function useDemoOverview() {
  return useQuery({
    queryKey: ["demo-overview"],
    queryFn: () => apiRequest<DemoOverviewResponse>("/api/v1/demo/overview"),
    staleTime: 60_000,
  });
}

export function useDemoQuestions() {
  return useQuery({
    queryKey: ["demo-questions"],
    queryFn: () => apiRequest<DemoQuestionsResponse>("/api/v1/demo/questions"),
    staleTime: 5 * 60_000,
  });
}

// ---------- Chat ----------
export function useConversations() {
  return useQuery({
    queryKey: ["conversations"],
    queryFn: () =>
      apiRequest<{ conversations: ConversationResponse[]; total: number }>(
        "/api/v1/chat/conversations",
      ),
  });
}

export function useConversation(id: string | undefined) {
  return useQuery({
    queryKey: ["conversation", id],
    queryFn: () =>
      apiRequest<ConversationDetailResponse>(
        `/api/v1/chat/conversations/${id}`,
      ),
    enabled: !!id,
  });
}

export function useSendChat() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: {
      question: string;
      conversation_id?: string | null;
      document_ids?: string[] | null;
    }) =>
      apiRequest<ChatResponse>("/api/v1/chat", {
        method: "POST",
        json: body,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["conversations"] });
    },
  });
}

export function useDeleteConversation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) =>
      apiRequest<void>(`/api/v1/chat/conversations/${id}`, {
        method: "DELETE",
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["conversations"] });
    },
  });
}

// ---------- Sources ----------
export interface SourceChunk {
  chunk_id: string;
  chunk_index: number;
  page_number: number | null;
  page_end: number | null;
  section: string | null;
  content_preview: string;
}

export interface DocumentSourcesResponse {
  document_id: string;
  filename: string;
  file_type: string;
  total_chunks: number;
  chunks: SourceChunk[];
}

export function useDocumentSources(documentId: string | undefined) {
  return useQuery({
    queryKey: ["sources", documentId],
    queryFn: () =>
      apiRequest<DocumentSourcesResponse>(`/api/v1/sources/${documentId}`),
    enabled: !!documentId,
  });
}