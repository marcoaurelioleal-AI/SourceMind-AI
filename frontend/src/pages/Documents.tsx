import { RefreshCw } from "lucide-react";
import { useState } from "react";
import { documentsApi, getApiErrorMessage } from "../api/client";
import { DocumentList } from "../components/DocumentList";
import { DocumentUploader } from "../components/DocumentUploader";
import { LoadingState } from "../components/LoadingState";
import type { AppView, DocumentChunk, DocumentItem, User } from "../types";

interface DocumentsProps {
  user: User;
  documents: DocumentItem[];
  selectedDocumentId: number | null;
  loading: boolean;
  onDocumentsChange: (documents: DocumentItem[]) => void;
  onSelectDocument: (documentId: number) => void;
  onNavigate: (view: AppView) => void;
  onReload: () => Promise<void>;
}

export function Documents({
  user,
  documents,
  selectedDocumentId,
  loading,
  onDocumentsChange,
  onSelectDocument,
  onNavigate,
  onReload,
}: DocumentsProps) {
  const [chunks, setChunks] = useState<DocumentChunk[]>([]);
  const [activeDocument, setActiveDocument] = useState<DocumentItem | null>(null);
  const [chunkError, setChunkError] = useState<string | null>(null);

  const canUpload = user.role === "admin" || user.role === "analyst";
  const canDelete = user.role === "admin";

  async function inspect(document: DocumentItem) {
    setActiveDocument(document);
    setChunkError(null);
    try {
      const result = await documentsApi.chunks(document.id);
      setChunks(result);
    } catch (error) {
      setChunks([]);
      setChunkError(getApiErrorMessage(error));
    }
  }

  async function remove(document: DocumentItem) {
    try {
      await documentsApi.remove(document.id);
      onDocumentsChange(documents.filter((item) => item.id !== document.id));
      if (activeDocument?.id === document.id) {
        setActiveDocument(null);
        setChunks([]);
      }
    } catch (error) {
      setChunkError(getApiErrorMessage(error));
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-ink">Documentos</h1>
          <p className="mt-1 text-sm text-ink/60">Ingestao, processamento e inspecao dos chunks indexados.</p>
        </div>
        <button
          type="button"
          onClick={onReload}
          className="inline-flex items-center gap-2 rounded border border-line bg-white px-3 py-2 text-sm font-semibold text-ink hover:bg-paper"
        >
          <RefreshCw size={16} />
          Atualizar
        </button>
      </div>

      <DocumentUploader
        canUpload={canUpload}
        onUploaded={(document) => onDocumentsChange([document, ...documents.filter((item) => item.id !== document.id)])}
      />

      {loading ? (
        <LoadingState label="Carregando documentos..." />
      ) : (
        <DocumentList
          documents={documents}
          selectedDocumentId={selectedDocumentId}
          canDelete={canDelete}
          onInspect={inspect}
          onDelete={remove}
          onOpenChat={(document) => {
            onSelectDocument(document.id);
            onNavigate("chat");
          }}
        />
      )}

      <section className="rounded-lg border border-line bg-white p-5 shadow-panel">
        <h2 className="text-lg font-semibold text-ink">
          {activeDocument ? `Chunks de ${activeDocument.original_filename}` : "Chunks do documento"}
        </h2>
        <p className="mt-1 text-sm text-ink/60">Trechos recuperaveis que alimentam a busca vetorial.</p>
        {chunkError && <p className="mt-4 rounded border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700">{chunkError}</p>}
        <div className="mt-5 grid gap-3 lg:grid-cols-2">
          {chunks.length > 0 ? (
            chunks.slice(0, 8).map((chunk) => (
              <article key={chunk.id} className="rounded-lg border border-line bg-paper p-4">
                <div className="mb-2 flex items-center justify-between text-xs font-semibold text-ink/55">
                  <span>Chunk #{chunk.chunk_index}</span>
                  <span>Pagina {chunk.page_number ?? "n/a"}</span>
                </div>
                <p className="text-sm leading-6 text-ink/70">{chunk.excerpt}</p>
              </article>
            ))
          ) : (
            <div className="rounded-lg border border-dashed border-line bg-paper p-6 text-sm text-ink/55">
              Selecione um documento para visualizar seus chunks.
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
