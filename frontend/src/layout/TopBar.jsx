import React from "react";
import { LogOut } from "lucide-react";

export function TopBar({ liveConnected, user, onLogout }) {
  return (
    <header className="flex items-center justify-between border-b border-surface-border bg-surface-card px-4 py-3 md:hidden">
      <div className="flex items-center gap-2">
        <span className="text-sm font-bold text-white">Money Manager</span>
        <span
          title={liveConnected ? "Live events connected" : "Connecting..."}
          className={`h-2 w-2 rounded-full ${liveConnected ? "bg-emerald-400" : "bg-zinc-500"}`}
        />
      </div>
      <div className="flex items-center gap-2 text-xs text-zinc-400">
        <span>{user?.display_name}</span>
        <button onClick={onLogout} title="Sign out" className="text-zinc-400 hover:text-white">
          <LogOut className="h-4 w-4" />
        </button>
      </div>
    </header>
  );
}
