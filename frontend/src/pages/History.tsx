import { Clock3 } from "lucide-react";
import type { DocumentItem, QuestionItem } from "../types";

interface HistoryProps {
  questions: QuestionItem[];
  documents: DocumentItem[];
}

export function History({ questions, documents }: HistoryProps) {
  function documentName(documentId: number): string {
    return documents.find((document) => document.id === documentId)?.original_filename ?? `Documento #${documentId}`;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-ink">Historico</h1>
        <p className="mt-1 text-sm text-ink/60">Perguntas anteriores, respostas geradas e fontes associadas.</p>
      </div>

      {questions.length === 0 ? (
        <div className="rounded-lg border border-dashed border-line bg-white p-8 text-center text-ink/55">
          O historico aparecera apos as primeiras consultas.
        </div>
      ) : (
        <div className="space-y-4">
          {questions.map((item) => (
            <article key={item.id} className="rounded-lg border border-line bg-white p-5 shadow-panel">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="text-sm font-semibold text-moss">{documentName(item.document_id)}</p>
                <span className="inline-flex items-center gap-2 text-xs text-ink/50">
                  <Clock3 size={14} />
                  {new Date(item.created_at).toLocaleString("pt-BR")}
                </span>
              </div>
              <h2 className="mt-4 text-base font-semibold text-ink">{item.question}</h2>
              <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-ink/70">{item.answer}</p>
              <div className="mt-4 flex flex-wrap gap-2 text-xs text-ink/55">
                <span className="rounded bg-paper px-2 py-1">{item.provider_used}</span>
                <span className="rounded bg-paper px-2 py-1">{item.model_used}</span>
                <span className="rounded bg-paper px-2 py-1">{item.latency_ms} ms</span>
                <span className="rounded bg-paper px-2 py-1">{item.sources.length} fontes</span>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
