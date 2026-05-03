import { Activity, FileCheck2, MessageSquareText, ThumbsUp } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { MetricCard } from "../components/MetricCard";
import type { DocumentMetric, MetricsOverview } from "../types";

interface DashboardProps {
  overview: MetricsOverview | null;
  documentMetrics: DocumentMetric[];
}

export function Dashboard({ overview, documentMetrics }: DashboardProps) {
  const chartData = documentMetrics.slice(0, 6).map((document) => ({
    name: document.original_filename.length > 18 ? `${document.original_filename.slice(0, 18)}...` : document.original_filename,
    perguntas: document.questions_count,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-ink">Dashboard</h1>
        <p className="mt-1 text-sm text-ink/60">Visao operacional dos documentos, perguntas e qualidade percebida.</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          title="Documentos processados"
          value={overview?.processed_documents ?? 0}
          detail={`${overview?.total_documents ?? 0} documentos no total`}
          icon={FileCheck2}
        />
        <MetricCard title="Perguntas feitas" value={overview?.total_questions ?? 0} icon={MessageSquareText} />
        <MetricCard
          title="Feedback positivo"
          value={`${Math.round((overview?.positive_feedback_rate ?? 0) * 100)}%`}
          icon={ThumbsUp}
        />
        <MetricCard title="Latencia media" value={`${Math.round(overview?.average_latency_ms ?? 0)} ms`} icon={Activity} />
      </div>

      <section className="rounded-lg border border-line bg-white p-5 shadow-panel">
        <div className="mb-5">
          <h2 className="text-lg font-semibold text-ink">Perguntas por documento</h2>
          <p className="mt-1 text-sm text-ink/60">Documentos mais consultados pelo time.</p>
        </div>
        <div className="h-72">
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#dedbd0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="perguntas" fill="#4f7b5d" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex h-full items-center justify-center rounded border border-dashed border-line bg-paper text-sm text-ink/55">
              As metricas aparecerao apos as primeiras perguntas.
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
