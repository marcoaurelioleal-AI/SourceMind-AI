import type { LucideIcon } from "lucide-react";

interface MetricCardProps {
  title: string;
  value: string | number;
  detail?: string;
  icon: LucideIcon;
}

export function MetricCard({ title, value, detail, icon: Icon }: MetricCardProps) {
  return (
    <div className="rounded-lg border border-line bg-white p-5 shadow-panel">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-ink/60">{title}</p>
          <p className="mt-2 text-3xl font-semibold text-ink">{value}</p>
        </div>
        <div className="flex h-10 w-10 items-center justify-center rounded bg-mint text-moss">
          <Icon size={20} />
        </div>
      </div>
      {detail && <p className="mt-4 text-sm text-ink/55">{detail}</p>}
    </div>
  );
}
