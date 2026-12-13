export type DocumentType = "DEMO" | "UPLOAD";
export type DocumentStatus = "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED";

export interface DocumentResponse {
  id: string;
  filename: string;
  original_filename: string;
  file_type: "pdf" | "docx" | "txt";
  file_size: number;
  document_type: DocumentType;
  status: DocumentStatus;
  total_pages: number;
  total_chunks: number;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface DocumentListResponse {
  documents: DocumentResponse[];
  total: number;
}

export interface DocumentStatusResponse {
  id: string;
  status: DocumentStatus;
  total_chunks: number;
  error_message: string | null;
}

export interface SourceCitation {
  document_id: string;
  chunk_id: string;
  filename: string;
  file_type: string;
  page_number: number | null;
  page_end: number | null;
  section: string | null;
  chunk_index: number;
  similarity: number;
}

export interface ChatResponse {
  conversation_id: string;
  answer: string;
  found: boolean;
  sources: SourceCitation[];
  retrieval: { top_k: number; threshold: number; chunks_returned: number };
}

export interface ConversationResponse {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface MessageResponse {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources: SourceCitation[];
  created_at: string;
}

export interface ConversationDetailResponse extends ConversationResponse {
  messages: MessageResponse[];
}

export interface HealthResponse {
  status: string;
  version: string;
  environment: string;
  database: "ok" | "unavailable";
}

export interface DemoOverviewResponse {
  documents: DocumentResponse[];
  total_documents: number;
  total_chunks: number;
}

export interface DemoQuestion {
  document: string;
  question: string;
}

export interface DemoQuestionsResponse {
  questions: DemoQuestion[];
}

export interface ApiErrorBody {
  error: { code: string; message: string; details?: Record<string, unknown> };
}