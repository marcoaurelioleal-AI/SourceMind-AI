import { Activity, AlertCircle, FileText, Gauge, MessageCircle, ThumbsUp } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { MetricCard } from "../components/MetricCard";
import type { DocumentMetric, RagMetrics } from "../types";

interface MetricsProps {
  ragMetrics: RagMetrics | null;
  documentMetrics: DocumentMetric[];
  metricsError: string | null;
}

export function Metrics({ ragMetrics, documentMetrics, metricsError }: MetricsProps) {
  const chartData = documentMetrics.map((document) => ({
    name: document.original_filename.length > 22 ? `${document.original_filename.slice(0, 22)}...` : document.original_filename,
    perguntas: document.questions_count,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-ink">Metricas RAG</h1>
        <p className="mt-1 text-sm text-ink/60">Indicadores para acompanhar uso, qualidade e latencia.</p>
      </div>

      {metricsError && (
        <div className="rounded-lg border border-amber/30 bg-amber/10 p-4 text-sm text-ink/70">{metricsError}</div>
      )}

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        <MetricCard title="Perguntas" value={ragMetrics?.total_questions ?? 0} icon={MessageCircle} />
        <MetricCard title="Chunks medios" value={(ragMetrics?.average_chunks_used ?? 0).toFixed(1)} icon={FileText} />
        <MetricCard title="Sem resposta" value={ragMetrics?.unanswered_questions ?? 0} icon={AlertCircle} />
        <MetricCard title="Latencia" value={`${Math.round(ragMetrics?.average_latency_ms ?? 0)} ms`} icon={Gauge} />
        <MetricCard
          title="Feedback positivo"
          value={`${Math.round((ragMetrics?.positive_feedback_rate ?? 0) * 100)}%`}
          icon={ThumbsUp}
        />
      </div>

      <section className="rounded-lg border border-line bg-white p-5 shadow-panel">
        <div className="mb-5 flex items-center gap-2">
          <Activity size={18} className="text-moss" />
          <h2 className="text-lg font-semibold text-ink">Documentos mais consultados</h2>
        </div>
        <div className="h-80">
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" margin={{ left: 32 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#dedbd0" />
                <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} />
                <YAxis type="category" dataKey="name" width={170} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="perguntas" fill="#34513f" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex h-full items-center justify-center rounded border border-dashed border-line bg-paper text-sm text-ink/55">
              Ainda nao ha consultas suficientes para ranking.
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
