import React from "react";
import { NavLink } from "react-router-dom";
import { ICON_MAP } from "../config/meta";

export function BottomBar({ tabs }) {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-30 grid grid-cols-6 border-t border-surface-border bg-surface-card md:hidden">
      {tabs.map((tab) => {
        const Icon = ICON_MAP[tab.icon];
        return (
          <NavLink
            key={tab.key}
            to={tab.path}
            className={({ isActive }) =>
              `flex flex-col items-center justify-center gap-1 py-2 text-[10px] font-medium ${
                isActive ? "text-accent-expense" : "text-zinc-400"
              }`
            }
          >
            {Icon && <Icon className="h-5 w-5" />}
            <span className="truncate">{tab.label}</span>
          </NavLink>
        );
      })}
    </nav>
  );
}
