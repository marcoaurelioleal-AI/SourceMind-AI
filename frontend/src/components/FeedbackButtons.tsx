import { ThumbsDown, ThumbsUp } from "lucide-react";
import { useState } from "react";
import { feedbackApi, getApiErrorMessage } from "../api/client";

interface FeedbackButtonsProps {
  questionId: number;
}

export function FeedbackButtons({ questionId }: FeedbackButtonsProps) {
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function submit(isHelpful: boolean) {
    setSubmitting(true);
    setStatus(null);
    try {
      await feedbackApi.create(questionId, {
        rating,
        is_helpful: isHelpful,
        comment: comment.trim() || null,
      });
      setStatus("Feedback registrado.");
    } catch (error) {
      setStatus(getApiErrorMessage(error));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="rounded-lg border border-line bg-white p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm font-semibold text-ink">Avaliar resposta</p>
        <div className="flex items-center gap-1">
          {[1, 2, 3, 4, 5].map((value) => (
            <button
              key={value}
              type="button"
              onClick={() => setRating(value)}
              className={`h-8 w-8 rounded text-sm font-semibold ${
                rating === value ? "bg-ink text-white" : "bg-paper text-ink/70 hover:bg-mint"
              }`}
              title={`Nota ${value}`}
            >
              {value}
            </button>
          ))}
        </div>
      </div>
      <textarea
        value={comment}
        onChange={(event) => setComment(event.target.value)}
        rows={2}
        className="mt-3 w-full rounded border border-line bg-paper px-3 py-2 text-sm outline-none ring-leaf/20 placeholder:text-ink/35 focus:border-leaf focus:ring-4"
        placeholder="Comentario opcional"
      />
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <button
          type="button"
          disabled={submitting}
          onClick={() => submit(true)}
          className="inline-flex items-center gap-2 rounded bg-leaf px-3 py-2 text-sm font-semibold text-white hover:bg-moss disabled:cursor-not-allowed disabled:opacity-60"
        >
          <ThumbsUp size={16} />
          Util
        </button>
        <button
          type="button"
          disabled={submitting}
          onClick={() => submit(false)}
          className="inline-flex items-center gap-2 rounded border border-line px-3 py-2 text-sm font-semibold text-ink hover:bg-paper disabled:cursor-not-allowed disabled:opacity-60"
        >
          <ThumbsDown size={16} />
          Nao util
        </button>
        {status && <span className="text-sm text-ink/60">{status}</span>}
      </div>
    </div>
  );
}
