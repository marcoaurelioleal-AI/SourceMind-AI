import { useCallback, useEffect, useMemo, useState } from "react";
import {
  authApi,
  clearToken,
  documentsApi,
  getApiErrorMessage,
  getStoredToken,
  healthApi,
  metricsApi,
  questionsApi,
} from "./api/client";
import { LoadingState } from "./components/LoadingState";
import { Sidebar } from "./components/Sidebar";
import { AuthPage } from "./pages/AuthPage";
import { Chat } from "./pages/Chat";
import { Dashboard } from "./pages/Dashboard";
import { Documents } from "./pages/Documents";
import { History } from "./pages/History";
import { Metrics } from "./pages/Metrics";
import type { AppView, DocumentItem, DocumentMetric, HealthStatus, MetricsOverview, QuestionItem, RagMetrics, User } from "./types";

export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [activeView, setActiveView] = useState<AppView>("dashboard");
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [questions, setQuestions] = useState<QuestionItem[]>([]);
  const [overview, setOverview] = useState<MetricsOverview | null>(null);
  const [ragMetrics, setRagMetrics] = useState<RagMetrics | null>(null);
  const [documentMetrics, setDocumentMetrics] = useState<DocumentMetric[]>([]);
  const [selectedDocumentId, setSelectedDocumentId] = useState<number | null>(null);
  const [initializing, setInitializing] = useState(true);
  const [loadingDocuments, setLoadingDocuments] = useState(false);
  const [appError, setAppError] = useState<string | null>(null);
  const [metricsError, setMetricsError] = useState<string | null>(null);

  const canReadMetrics = user?.role === "admin" || user?.role === "analyst";

  const loadHealth = useCallback(async () => {
    try {
      setHealth(await healthApi.check());
    } catch {
      setHealth(null);
    }
  }, []);

  const loadDocuments = useCallback(async () => {
    setLoadingDocuments(true);
    try {
      const result = await documentsApi.list();
      setDocuments(result);
      setSelectedDocumentId((current) => current ?? result.find((item) => item.processing_status === "processed")?.id ?? null);
    } catch (error) {
      setAppError(getApiErrorMessage(error));
    } finally {
      setLoadingDocuments(false);
    }
  }, []);

  const loadQuestions = useCallback(async () => {
    try {
      setQuestions(await questionsApi.list());
    } catch (error) {
      setAppError(getApiErrorMessage(error));
    }
  }, []);

  const loadMetrics = useCallback(async () => {
    if (!canReadMetrics) {
      setOverview(null);
      setRagMetrics(null);
      setDocumentMetrics([]);
      setMetricsError("Metricas estao disponiveis para perfis admin e analyst.");
      return;
    }

    setMetricsError(null);
    try {
      const [overviewResult, ragResult, documentResult] = await Promise.all([
        metricsApi.overview(),
        metricsApi.rag(),
        metricsApi.documents(),
      ]);
      setOverview(overviewResult);
      setRagMetrics(ragResult);
      setDocumentMetrics(documentResult);
    } catch (error) {
      setMetricsError(getApiErrorMessage(error));
    }
  }, [canReadMetrics]);

  const refreshWorkspace = useCallback(async () => {
    await Promise.all([loadHealth(), loadDocuments(), loadQuestions(), loadMetrics()]);
  }, [loadDocuments, loadHealth, loadMetrics, loadQuestions]);

  useEffect(() => {
    async function initialize() {
      await loadHealth();
      const token = getStoredToken();
      if (!token) {
        setInitializing(false);
        return;
      }

      try {
        const currentUser = await authApi.me();
        setUser(currentUser);
      } catch {
        clearToken();
      } finally {
        setInitializing(false);
      }
    }

    void initialize();
  }, [loadHealth]);

  useEffect(() => {
    if (user) {
      void refreshWorkspace();
    }
  }, [refreshWorkspace, user]);

  const selectedDocument = useMemo(
    () => documents.find((document) => document.id === selectedDocumentId) ?? null,
    [documents, selectedDocumentId],
  );

  function logout() {
    clearToken();
    setUser(null);
    setDocuments([]);
    setQuestions([]);
    setOverview(null);
    setRagMetrics(null);
    setDocumentMetrics([]);
    setSelectedDocumentId(null);
    setActiveView("dashboard");
  }

  if (initializing) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-paper p-6">
        <LoadingState label="Inicializando SourceMind AI..." />
      </main>
    );
  }

  if (!user) {
    return <AuthPage onAuthenticated={setUser} />;
  }

  return (
    <div className="min-h-screen bg-paper text-ink">
      <Sidebar activeView={activeView} user={user} health={health} onNavigate={setActiveView} onLogout={logout} />
      <main className="ml-72 min-h-screen px-8 py-7">
        {appError && (
          <div className="mb-5 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {appError}
          </div>
        )}

        {activeView === "dashboard" && <Dashboard overview={overview} documentMetrics={documentMetrics} />}
        {activeView === "documents" && (
          <Documents
            user={user}
            documents={documents}
            selectedDocumentId={selectedDocumentId}
            loading={loadingDocuments}
            onDocumentsChange={setDocuments}
            onSelectDocument={setSelectedDocumentId}
            onNavigate={setActiveView}
            onReload={refreshWorkspace}
          />
        )}
        {activeView === "chat" && (
          <Chat documents={documents} selectedDocumentId={selectedDocument?.id ?? null} onSelectDocument={setSelectedDocumentId} />
        )}
        {activeView === "history" && <History questions={questions} documents={documents} />}
        {activeView === "metrics" && (
          <Metrics ragMetrics={ragMetrics} documentMetrics={documentMetrics} metricsError={metricsError} />
        )}
      </main>
    </div>
  );
}
