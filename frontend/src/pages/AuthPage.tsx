import { BrainCircuit, LogIn, UserPlus } from "lucide-react";
import { FormEvent, useState } from "react";
import { authApi, getApiBaseUrl, getApiErrorMessage, storeToken } from "../api/client";
import type { User, UserRole } from "../types";

interface AuthPageProps {
  onAuthenticated: (user: User) => void;
}

export function AuthPage({ onAuthenticated }: AuthPageProps) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("admin@sourcemind.ai");
  const [password, setPassword] = useState("admin123");
  const [role, setRole] = useState<UserRole>("viewer");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      if (mode === "register") {
        await authApi.register({ name, email, password, role });
      }
      const token = await authApi.login({ email, password });
      storeToken(token.access_token);
      const user = await authApi.me();
      onAuthenticated(user);
    } catch (caughtError) {
      setError(getApiErrorMessage(caughtError));
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-paper px-6 py-10 text-ink">
      <div className="mx-auto grid min-h-[calc(100vh-5rem)] max-w-6xl items-center gap-8 lg:grid-cols-[1fr_430px]">
        <section>
          <div className="flex h-14 w-14 items-center justify-center rounded-lg bg-ink text-white">
            <BrainCircuit size={28} />
          </div>
          <h1 className="mt-6 max-w-2xl text-5xl font-semibold leading-tight text-ink">SourceMind AI</h1>
          <p className="mt-5 max-w-2xl text-lg leading-8 text-ink/68">
            Plataforma RAG para consulta inteligente de documentos internos, com fontes verificaveis, historico,
            feedback humano e metricas de uso.
          </p>
          <div className="mt-8 grid max-w-2xl gap-3 sm:grid-cols-3">
            {["RAG", "pgvector", "LLM Providers"].map((item) => (
              <div key={item} className="rounded-lg border border-line bg-white p-4 text-sm font-semibold shadow-panel">
                {item}
              </div>
            ))}
          </div>
        </section>

        <section className="rounded-lg border border-line bg-white p-6 shadow-panel">
          <div className="flex rounded bg-paper p-1">
            <button
              type="button"
              onClick={() => setMode("login")}
              className={`flex flex-1 items-center justify-center gap-2 rounded px-3 py-2 text-sm font-semibold ${
                mode === "login" ? "bg-white text-ink shadow-sm" : "text-ink/55"
              }`}
            >
              <LogIn size={16} />
              Login
            </button>
            <button
              type="button"
              onClick={() => setMode("register")}
              className={`flex flex-1 items-center justify-center gap-2 rounded px-3 py-2 text-sm font-semibold ${
                mode === "register" ? "bg-white text-ink shadow-sm" : "text-ink/55"
              }`}
            >
              <UserPlus size={16} />
              Registro
            </button>
          </div>

          <form onSubmit={submit} className="mt-6 space-y-4">
            {mode === "register" && (
              <label className="block text-sm font-medium text-ink">
                Nome
                <input
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  required
                  minLength={2}
                  className="mt-2 w-full rounded border border-line bg-paper px-3 py-2.5 outline-none focus:border-leaf"
                />
              </label>
            )}

            <label className="block text-sm font-medium text-ink">
              Email
              <input
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
                className="mt-2 w-full rounded border border-line bg-paper px-3 py-2.5 outline-none focus:border-leaf"
              />
            </label>

            <label className="block text-sm font-medium text-ink">
              Senha
              <input
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
                className="mt-2 w-full rounded border border-line bg-paper px-3 py-2.5 outline-none focus:border-leaf"
              />
            </label>

            {mode === "register" && (
              <label className="block text-sm font-medium text-ink">
                Perfil
                <select
                  value={role}
                  onChange={(event) => setRole(event.target.value as UserRole)}
                  className="mt-2 w-full rounded border border-line bg-paper px-3 py-2.5 outline-none focus:border-leaf"
                >
                  <option value="viewer">viewer</option>
                  <option value="analyst">analyst</option>
                  <option value="admin">admin</option>
                </select>
              </label>
            )}

            {error && <p className="rounded border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded bg-ink px-4 py-3 text-sm font-semibold text-white transition hover:bg-moss disabled:cursor-not-allowed disabled:opacity-55"
            >
              {loading ? "Entrando..." : mode === "login" ? "Entrar" : "Criar conta e entrar"}
            </button>
          </form>

          <p className="mt-5 rounded bg-paper px-3 py-2 text-xs leading-5 text-ink/55">API: {getApiBaseUrl()}</p>
        </section>
      </div>
    </main>
  );
}
