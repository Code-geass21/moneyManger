import React, { useState } from "react";
import { api } from "../../api/client";
import { Button } from "../../components/ui/Button";

export function LoginPage({ onAuthenticated }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const { data } = await api.post("/auth/login", { username, password });
      localStorage.setItem("mm_token", data.access_token);
      onAuthenticated();
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-surface-bg p-4">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm space-y-4 rounded-2xl border border-surface-border bg-surface-card p-6"
      >
        <div>
          <h1 className="text-xl font-bold text-white">Money Manager</h1>
          <p className="mt-1 text-xs text-zinc-400">Sign in to your self-hosted ledger.</p>
        </div>
        {error && <p className="rounded-lg bg-red-500/10 p-2.5 text-xs text-red-400">{error}</p>}
        <div className="space-y-1">
          <label className="text-xs text-zinc-400">Username</label>
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
            className="w-full rounded-lg border border-surface-border bg-surface-bg px-3 py-2 text-sm text-white outline-none focus:border-accent-expense"
          />
        </div>
        <div className="space-y-1">
          <label className="text-xs text-zinc-400">Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            className="w-full rounded-lg border border-surface-border bg-surface-bg px-3 py-2 text-sm text-white outline-none focus:border-accent-expense"
          />
        </div>
        <Button type="submit" disabled={loading} className="w-full">
          {loading ? "Signing in..." : "Sign In"}
        </Button>
      </form>
    </div>
  );
}
