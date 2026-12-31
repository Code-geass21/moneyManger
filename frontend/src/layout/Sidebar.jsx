import React from "react";
import { NavLink } from "react-router-dom";
import { LogOut } from "lucide-react";
import { ICON_MAP } from "../config/meta";

export function Sidebar({ tabs, version, user, onLogout }) {
  return (
    <aside className="hidden w-60 flex-col border-r border-surface-border bg-surface-card md:flex">
      <div className="border-b border-surface-border px-5 py-4">
        <p className="text-base font-bold tracking-tight text-white">Money Manager</p>
        <p className="text-xs text-zinc-400">v{version || "0.1.0"}</p>
      </div>
      <nav className="flex-1 space-y-1 p-3">
        {tabs.map((tab) => {
          const Icon = ICON_MAP[tab.icon];
          return (
            <NavLink
              key={tab.key}
              to={tab.path}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
                  isActive
                    ? "bg-accent-expense/15 text-accent-expense"
                    : "text-zinc-400 hover:bg-surface-elevated hover:text-zinc-100"
                }`
              }
            >
              {Icon && <Icon className="h-4 w-4" />}
              <span>{tab.label}</span>
            </NavLink>
          );
        })}
      </nav>
      <div className="border-t border-surface-border p-3">
        <div className="flex items-center justify-between rounded-lg bg-surface-elevated px-3 py-2">
          <div className="min-w-0">
            <p className="truncate text-xs font-medium text-zinc-100">{user?.display_name}</p>
            <p className="truncate text-[11px] text-zinc-400">@{user?.username}</p>
          </div>
          <button onClick={onLogout} title="Sign out" className="text-zinc-400 hover:text-white">
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    </aside>
  );
}
