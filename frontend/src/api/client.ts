import axios, { AxiosError } from "axios";
import type {
  AskResponse,
  AuthToken,
  DocumentChunk,
  DocumentItem,
  DocumentMetric,
  FeedbackItem,
  FeedbackPayload,
  HealthStatus,
  LoginPayload,
  MetricsOverview,
  QuestionItem,
  RagMetrics,
  RegisterPayload,
  User,
} from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const TOKEN_KEY = "sourcemind_token";

export const api = axios.create({
  baseURL: API_URL,
  timeout: 60000,
});

api.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function getStoredToken(): string | null {
  return window.localStorage.getItem(TOKEN_KEY);
}

export function storeToken(token: string): void {
  window.localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  window.localStorage.removeItem(TOKEN_KEY);
}

export function getApiBaseUrl(): string {
  return API_URL;
}

export function getApiErrorMessage(error: unknown): string {
  if (error instanceof AxiosError) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") {
      return detail;
    }
    if (Array.isArray(detail) && detail.length > 0) {
      return detail.map((item) => item.msg ?? "Erro de validacao.").join(" ");
    }
    if (error.code === "ECONNABORTED") {
      return "A API demorou para responder. Tente novamente em instantes.";
    }
    if (!error.response) {
      return "Nao foi possivel conectar ao backend. Verifique se a API esta rodando.";
    }
  }
  return "Ocorreu um erro inesperado.";
}

export const authApi = {
  login: async (payload: LoginPayload): Promise<AuthToken> => {
    const { data } = await api.post<AuthToken>("/auth/login", payload);
    return data;
  },
  register: async (payload: RegisterPayload): Promise<User> => {
    const { data } = await api.post<User>("/auth/register", payload);
    return data;
  },
  me: async (): Promise<User> => {
    const { data } = await api.get<User>("/users/me");
    return data;
  },
};

export const healthApi = {
  check: async (): Promise<HealthStatus> => {
    const { data } = await api.get<HealthStatus>("/health");
    return data;
  },
};

export const documentsApi = {
  list: async (): Promise<DocumentItem[]> => {
    const { data } = await api.get<DocumentItem[]>("/documents");
    return data;
  },
  upload: async (file: File): Promise<DocumentItem | null> => {
    const formData = new FormData();
    formData.append("file", file);
    const { data } = await api.post("/documents/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    if (!data?.document_id) {
      return null;
    }
    const document = await api.get<DocumentItem>(`/documents/${data.document_id}`);
    return document.data;
  },
  chunks: async (documentId: number): Promise<DocumentChunk[]> => {
    const { data } = await api.get<DocumentChunk[]>(`/documents/${documentId}/chunks`);
    return data;
  },
  remove: async (documentId: number): Promise<void> => {
    await api.delete(`/documents/${documentId}`);
  },
};

export const questionsApi = {
  ask: async (documentId: number, question: string): Promise<AskResponse> => {
    const { data } = await api.post<AskResponse>(`/documents/${documentId}/ask`, { question });
    return data;
  },
  list: async (): Promise<QuestionItem[]> => {
    const { data } = await api.get<QuestionItem[]>("/questions");
    return data;
  },
  byDocument: async (documentId: number): Promise<QuestionItem[]> => {
    const { data } = await api.get<QuestionItem[]>(`/documents/${documentId}/questions`);
    return data;
  },
};

export const feedbackApi = {
  create: async (questionId: number, payload: FeedbackPayload): Promise<FeedbackItem> => {
    const { data } = await api.post<FeedbackItem>(`/questions/${questionId}/feedback`, payload);
    return data;
  },
  list: async (questionId: number): Promise<FeedbackItem[]> => {
    const { data } = await api.get<FeedbackItem[]>(`/questions/${questionId}/feedback`);
    return data;
  },
};

export const metricsApi = {
  overview: async (): Promise<MetricsOverview> => {
    const { data } = await api.get<MetricsOverview>("/metrics/overview");
    return data;
  },
  rag: async (): Promise<RagMetrics> => {
    const { data } = await api.get<RagMetrics>("/metrics/rag");
    return data;
  },
  documents: async (): Promise<DocumentMetric[]> => {
    const { data } = await api.get<DocumentMetric[]>("/metrics/documents");
    return data;
  },
};
