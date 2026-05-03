import { UploadCloud } from "lucide-react";
import { useRef, useState } from "react";
import { documentsApi, getApiErrorMessage } from "../api/client";
import type { DocumentItem } from "../types";

interface DocumentUploaderProps {
  canUpload: boolean;
  onUploaded: (document: DocumentItem) => void;
}

export function DocumentUploader({ canUpload, onUploaded }: DocumentUploaderProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);

  async function upload(file: File | undefined) {
    if (!file) {
      return;
    }
    if (!file.name.toLowerCase().endsWith(".pdf") || file.type !== "application/pdf") {
      setMessage("Envie um arquivo PDF valido.");
      return;
    }

    setUploading(true);
    setMessage("Processando PDF, chunks e embeddings...");
    try {
      const document = await documentsApi.upload(file);
      if (document) {
        onUploaded(document);
        setMessage("Documento processado com sucesso.");
      }
    } catch (error) {
      setMessage(getApiErrorMessage(error));
    } finally {
      setUploading(false);
      if (inputRef.current) {
        inputRef.current.value = "";
      }
    }
  }

  return (
    <section className="rounded-lg border border-line bg-white p-5 shadow-panel">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="text-lg font-semibold text-ink">Upload de documento</h2>
          <p className="mt-1 text-sm text-ink/60">
            PDFs sao extraidos por pagina, quebrados em chunks e indexados com embeddings.
          </p>
        </div>
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          className="hidden"
          onChange={(event) => upload(event.target.files?.[0])}
        />
        <button
          type="button"
          disabled={!canUpload || uploading}
          onClick={() => inputRef.current?.click()}
          className="inline-flex items-center justify-center gap-2 rounded bg-ink px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-moss disabled:cursor-not-allowed disabled:opacity-55"
        >
          <UploadCloud size={18} />
          {uploading ? "Enviando" : "Selecionar PDF"}
        </button>
      </div>
      {!canUpload && (
        <p className="mt-4 rounded border border-amber/30 bg-amber/10 px-3 py-2 text-sm text-ink/70">
          O perfil viewer pode consultar documentos, mas upload fica restrito a admin e analyst.
        </p>
      )}
      {message && <p className="mt-4 text-sm text-ink/65">{message}</p>}
    </section>
  );
}
