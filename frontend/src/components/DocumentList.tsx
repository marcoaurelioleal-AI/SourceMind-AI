import { MessageSquare, Trash2 } from "lucide-react";
import type { DocumentItem } from "../types";

interface DocumentListProps {
  documents: DocumentItem[];
  selectedDocumentId?: number | null;
  canDelete: boolean;
  onOpenChat: (document: DocumentItem) => void;
  onInspect: (document: DocumentItem) => void;
  onDelete: (document: DocumentItem) => void;
}

const statusStyles: Record<string, string> = {
  processed: "bg-emerald-50 text-emerald-700 border-emerald-200",
  processing: "bg-sky-50 text-sky-700 border-sky-200",
  uploaded: "bg-amber-50 text-amber-700 border-amber-200",
  failed: "bg-rose-50 text-rose-700 border-rose-200",
};

export function DocumentList({
  documents,
  selectedDocumentId,
  canDelete,
  onOpenChat,
  onInspect,
  onDelete,
}: DocumentListProps) {
  if (documents.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-line bg-white p-8 text-center text-ink/60">
        Nenhum documento encontrado.
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-white shadow-panel">
      <div className="grid grid-cols-[1.6fr_0.7fr_0.7fr_0.8fr] gap-4 border-b border-line bg-paper px-5 py-3 text-xs font-semibold uppercase text-ink/55">
        <span>Documento</span>
        <span>Status</span>
        <span>Chunks</span>
        <span className="text-right">Acoes</span>
      </div>
      <div className="divide-y divide-line">
        {documents.map((document) => (
          <article
            key={document.id}
            className={`grid grid-cols-[1.6fr_0.7fr_0.7fr_0.8fr] items-center gap-4 px-5 py-4 ${
              selectedDocumentId === document.id ? "bg-mint/35" : "bg-white"
            }`}
          >
            <button type="button" onClick={() => onInspect(document)} className="min-w-0 text-left">
              <p className="truncate text-sm font-semibold text-ink">{document.original_filename}</p>
              <p className="mt-1 text-xs text-ink/55">
                {document.total_pages} paginas · {(document.file_size / 1024).toFixed(1)} KB
              </p>
            </button>
            <span
              className={`w-fit rounded border px-2 py-1 text-xs font-semibold ${
                statusStyles[document.processing_status] ?? "bg-paper text-ink/60 border-line"
              }`}
            >
              {document.processing_status}
            </span>
            <span className="text-sm text-ink/65">{document.total_chunks}</span>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => onOpenChat(document)}
                disabled={document.processing_status !== "processed"}
                className="inline-flex h-9 w-9 items-center justify-center rounded border border-line text-ink hover:bg-paper disabled:cursor-not-allowed disabled:opacity-45"
                title="Abrir chat"
              >
                <MessageSquare size={16} />
              </button>
              <button
                type="button"
                onClick={() => onDelete(document)}
                disabled={!canDelete}
                className="inline-flex h-9 w-9 items-center justify-center rounded border border-line text-ink hover:bg-paper disabled:cursor-not-allowed disabled:opacity-45"
                title="Remover documento"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
