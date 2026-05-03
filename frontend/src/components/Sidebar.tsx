import { BarChart3, Database, FileText, History, LayoutDashboard, LogOut, MessageSquare } from "lucide-react";
import type { AppView, HealthStatus, User } from "../types";

interface SidebarProps {
  activeView: AppView;
  user: User;
  health: HealthStatus | null;
  onNavigate: (view: AppView) => void;
  onLogout: () => void;
}

const items: Array<{ id: AppView; label: string; icon: typeof LayoutDashboard }> = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "documents", label: "Documentos", icon: FileText },
  { id: "chat", label: "Chat RAG", icon: MessageSquare },
  { id: "history", label: "Historico", icon: History },
  { id: "metrics", label: "Metricas", icon: BarChart3 },
];

export function Sidebar({ activeView, user, health, onNavigate, onLogout }: SidebarProps) {
  return (
    <aside className="fixed inset-y-0 left-0 z-20 flex w-72 flex-col border-r border-line bg-ink text-white">
      <div className="border-b border-white/10 px-6 py-6">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded bg-mint text-ink">
            <Database size={20} />
          </div>
          <div>
            <p className="text-lg font-semibold">SourceMind AI</p>
            <p className="text-xs text-white/60">RAG Operations Platform</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-5">
        {items.map((item) => {
          const Icon = item.icon;
          const isActive = activeView === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onNavigate(item.id)}
              className={`flex w-full items-center gap-3 rounded px-3 py-3 text-left text-sm transition ${
                isActive ? "bg-white text-ink shadow-sm" : "text-white/72 hover:bg-white/10 hover:text-white"
              }`}
            >
              <Icon size={18} />
              <span className="font-medium">{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="space-y-4 border-t border-white/10 p-5">
        <div className="rounded border border-white/10 bg-white/5 p-3">
          <div className="flex items-center justify-between gap-2">
            <p className="truncate text-sm font-medium">{user.name}</p>
            <span className="rounded bg-mint px-2 py-1 text-[11px] font-semibold uppercase tracking-wide text-ink">
              {user.role}
            </span>
          </div>
          <p className="mt-1 truncate text-xs text-white/55">{user.email}</p>
          <div className="mt-3 flex items-center gap-2 text-xs text-white/65">
            <span
              className={`h-2 w-2 rounded-full ${
                health?.database === "connected" ? "bg-emerald-400" : "bg-amber-300"
              }`}
            />
            <span>{health ? `${health.llm_provider} / ${health.database}` : "verificando API"}</span>
          </div>
        </div>

        <button
          type="button"
          onClick={onLogout}
          className="flex w-full items-center justify-center gap-2 rounded border border-white/15 px-3 py-2 text-sm text-white/80 transition hover:bg-white/10 hover:text-white"
        >
          <LogOut size={16} />
          Sair
        </button>
      </div>
    </aside>
  );
}
