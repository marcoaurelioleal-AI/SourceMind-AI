import { ChatPanel } from "../components/ChatPanel";
import type { DocumentItem } from "../types";

interface ChatProps {
  documents: DocumentItem[];
  selectedDocumentId: number | null;
  onSelectDocument: (documentId: number) => void;
}

export function Chat({ documents, selectedDocumentId, onSelectDocument }: ChatProps) {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-ink">Chat RAG</h1>
        <p className="mt-1 text-sm text-ink/60">Pergunte ao documento e confira as fontes usadas na resposta.</p>
      </div>
      <ChatPanel documents={documents} selectedDocumentId={selectedDocumentId} onSelectDocument={onSelectDocument} />
    </div>
  );
}
