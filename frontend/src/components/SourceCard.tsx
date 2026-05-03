import { FileSearch } from "lucide-react";
import type { QuestionSource } from "../types";

interface SourceCardProps {
  source: QuestionSource;
}

export function SourceCard({ source }: SourceCardProps) {
  const similarity = Math.round(source.similarity_score * 100);

  return (
    <article className="rounded-lg border border-line bg-paper p-4">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-sm font-semibold text-ink">
          <FileSearch size={16} />
          <span>Pagina {source.page_number ?? "n/a"}</span>
        </div>
        <span className="rounded bg-white px-2 py-1 text-xs font-medium text-moss">
          {similarity}% similar
        </span>
      </div>
      <p className="mt-3 text-sm leading-6 text-ink/70">{source.excerpt}</p>
    </article>
  );
}
