export type UserRole = "admin" | "analyst" | "viewer";

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RegisterPayload extends LoginPayload {
  name: string;
  role: UserRole;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
}

export type ProcessingStatus = "uploaded" | "processing" | "processed" | "failed";

export interface DocumentItem {
  id: number;
  filename: string;
  original_filename: string;
  content_type: string;
  file_size: number;
  total_pages: number;
  total_chunks: number;
  processing_status: ProcessingStatus;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface DocumentUploadResponse {
  document_id: number;
  filename: string;
  total_pages: number;
  total_chunks: number;
  processing_status: ProcessingStatus;
}

export interface DocumentChunk {
  id: number;
  chunk_index: number;
  page_number: number | null;
  excerpt: string;
}

export interface QuestionSource {
  page_number: number | null;
  similarity_score: number;
  excerpt: string;
}

export interface QuestionMetadata {
  provider_used: string;
  model_used: string;
  latency_ms: number;
  chunks_used: number;
}

export interface AskResponse {
  question_id: number;
  answer: string;
  sources: QuestionSource[];
  metadata: QuestionMetadata;
}

export interface QuestionItem {
  id: number;
  user_id: number;
  document_id: number;
  question: string;
  answer: string;
  model_used: string;
  provider_used: string;
  retrieval_top_k: number;
  latency_ms: number;
  created_at: string;
  sources: QuestionSource[];
}

export interface FeedbackPayload {
  rating: number;
  is_helpful: boolean;
  comment?: string | null;
}

export interface FeedbackItem extends FeedbackPayload {
  id: number;
  question_id: number;
  user_id: number;
  created_at: string;
}

export interface MetricsOverview {
  total_documents: number;
  processed_documents: number;
  total_questions: number;
  positive_feedback_rate: number;
  average_latency_ms: number;
}

export interface RagMetrics {
  total_questions: number;
  average_chunks_used: number;
  unanswered_questions: number;
  average_latency_ms: number;
  positive_feedback_rate: number;
}

export interface DocumentMetric {
  document_id: number;
  original_filename: string;
  processing_status: string;
  questions_count: number;
}

export interface HealthStatus {
  status: string;
  database: string;
  llm_provider: string;
  environment: string;
}

export type AppView = "dashboard" | "documents" | "chat" | "history" | "metrics";
