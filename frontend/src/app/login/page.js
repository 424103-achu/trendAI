"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/store";

export default function LoginPage() {
  const [tab, setTab]         = useState("login");
  const [email, setEmail]     = useState("");
  const [password, setPassword] = useState("");
  const { login, register, loading, error } = useAuthStore();
  const router = useRouter();

  async function handleSubmit(e) {
    e.preventDefault();
    if (tab === "login") await login(email, password);
    else await register(email, password);
    // If no error, store was set — redirect
    const user = useAuthStore.getState().user;
    if (user) router.push("/dashboard");
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100 px-4">
      <div className="w-full max-w-sm">
        {/* Logo */}
        <div className="flex items-center gap-3 mb-10 justify-center">
          <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center text-white font-bold text-lg shadow-md">
            T
          </div>
          <div>
            <div className="text-lg font-bold text-gray-900">TrendAI</div>
            <div className="text-xs text-gray-500">Trend Intelligence</div>
          </div>
        </div>

        <div className="card-lg">
          {/* Tabs */}
          <div className="flex border-b border-gray-200 mb-6 -mx-6 px-6">
            {["login","register"].map((t) => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`pb-3 mr-6 text-sm font-medium border-b-2 transition-colors capitalize ${
                  tab === t
                    ? "border-brand-500 text-brand-700"
                    : "border-transparent text-gray-400 hover:text-gray-600"
                }`}
              >
                {t === "login" ? "Sign in" : "Create account"}
              </button>
            ))}
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-2">Email</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="input-field"
                placeholder="you@example.com"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-2">Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="input-field"
                placeholder="••••••••"
              />
            </div>

            {error && (
              <div className="text-sm text-red-700 bg-red-50 px-4 py-3 rounded-lg border border-red-200">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary py-3 bg-brand-500 font-semibold mt-6"
            >
              {loading ? "Please wait…" : tab === "login" ? "Sign in" : "Create account"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
