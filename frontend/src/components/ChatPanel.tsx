import { SendHorizontal } from "lucide-react";
import { useMemo, useState } from "react";
import { getApiErrorMessage, questionsApi } from "../api/client";
import type { AskResponse, DocumentItem } from "../types";
import { FeedbackButtons } from "./FeedbackButtons";
import { LoadingState } from "./LoadingState";
import { SourceCard } from "./SourceCard";

interface ChatPanelProps {
  documents: DocumentItem[];
  selectedDocumentId: number | null;
  onSelectDocument: (documentId: number) => void;
}

export function ChatPanel({ documents, selectedDocumentId, onSelectDocument }: ChatPanelProps) {
  const processedDocuments = useMemo(
    () => documents.filter((document) => document.processing_status === "processed"),
    [documents],
  );
  const [question, setQuestion] = useState("");
  const [response, setResponse] = useState<AskResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const activeDocumentId = selectedDocumentId ?? processedDocuments[0]?.id ?? null;

  async function ask() {
    if (!activeDocumentId || question.trim().length < 3) {
      setError("Selecione um documento processado e escreva uma pergunta com pelo menos 3 caracteres.");
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);
    try {
      const result = await questionsApi.ask(activeDocumentId, question.trim());
      setResponse(result);
      setQuestion("");
    } catch (caughtError) {
      setError(getApiErrorMessage(caughtError));
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="grid gap-5 xl:grid-cols-[minmax(0,1.3fr)_minmax(360px,0.7fr)]">
      <div className="rounded-lg border border-line bg-white p-5 shadow-panel">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="text-lg font-semibold text-ink">Consulta RAG</h2>
            <p className="mt-1 text-sm text-ink/60">Perguntas sao respondidas apenas com contexto recuperado.</p>
          </div>
          <select
            value={activeDocumentId ?? ""}
            onChange={(event) => onSelectDocument(Number(event.target.value))}
            className="min-w-72 rounded border border-line bg-paper px-3 py-2 text-sm text-ink outline-none focus:border-leaf"
          >
            {processedDocuments.length === 0 && <option value="">Nenhum documento processado</option>}
            {processedDocuments.map((document) => (
              <option key={document.id} value={document.id}>
                {document.original_filename}
              </option>
            ))}
          </select>
        </div>

        <div className="mt-5 min-h-[360px] rounded-lg border border-line bg-paper p-5">
          {!response && !loading && (
            <div className="flex h-full min-h-[300px] items-center justify-center text-center">
              <div>
                <p className="text-lg font-semibold text-ink">Pronto para consultar documentos internos</p>
                <p className="mt-2 max-w-xl text-sm leading-6 text-ink/60">
                  Escolha um documento processado e pergunte sobre politicas, processos, contratos ou manuais.
                </p>
              </div>
            </div>
          )}
          {loading && <LoadingState label="Recuperando chunks, montando prompt e gerando resposta..." />}
          {response && (
            <div className="space-y-5">
              <div className="rounded-lg bg-white p-5">
                <div className="mb-3 flex flex-wrap items-center gap-2 text-xs text-ink/55">
                  <span>{response.metadata.provider_used}</span>
                  <span>·</span>
                  <span>{response.metadata.model_used}</span>
                  <span>·</span>
                  <span>{response.metadata.latency_ms} ms</span>
                  <span>·</span>
                  <span>{response.metadata.chunks_used} chunks</span>
                </div>
                <p className="whitespace-pre-wrap text-sm leading-7 text-ink">{response.answer}</p>
              </div>
              <FeedbackButtons questionId={response.question_id} />
            </div>
          )}
        </div>

        <div className="mt-4 flex gap-3">
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            rows={3}
            className="min-h-[88px] flex-1 resize-none rounded border border-line bg-white px-4 py-3 text-sm text-ink outline-none ring-leaf/20 placeholder:text-ink/35 focus:border-leaf focus:ring-4"
            placeholder="Ex: Qual e a politica de reembolso?"
          />
          <button
            type="button"
            onClick={ask}
            disabled={loading || processedDocuments.length === 0}
            className="flex w-14 shrink-0 items-center justify-center rounded bg-ink text-white transition hover:bg-moss disabled:cursor-not-allowed disabled:opacity-50"
            title="Enviar pergunta"
          >
            <SendHorizontal size={20} />
          </button>
        </div>
        {error && <p className="mt-3 rounded border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
      </div>

      <aside className="rounded-lg border border-line bg-white p-5 shadow-panel">
        <h3 className="text-base font-semibold text-ink">Fontes verificaveis</h3>
        <p className="mt-1 text-sm text-ink/60">Trechos usados para fundamentar a resposta.</p>
        <div className="mt-5 space-y-3">
          {response?.sources?.length ? (
            response.sources.map((source, index) => <SourceCard key={`${source.page_number}-${index}`} source={source} />)
          ) : (
            <div className="rounded-lg border border-dashed border-line bg-paper p-6 text-sm text-ink/55">
              As fontes aparecerao aqui apos uma pergunta respondida.
            </div>
          )}
        </div>
      </aside>
    </section>
  );
}
