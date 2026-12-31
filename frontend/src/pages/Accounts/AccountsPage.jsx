import React from "react";
import { Wallet } from "lucide-react";

export function AccountsPage() {
  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-white">Accounts</h1>
        <p className="text-xs text-zinc-400">
          Grouped accounts with real-time calculated balances and custom profile avatars/icons
        </p>
      </div>

      <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-surface-border bg-surface-card/40 px-6 py-14 text-center">
        <Wallet className="mb-3 h-10 w-10 text-zinc-500" />
        <h3 className="text-base font-medium text-zinc-200">No accounts created yet</h3>
        <p className="mt-1 max-w-md text-xs text-zinc-400">
          Create account groups (Cash, Bank, Credit Card, Investments), assign custom profile icons,
          and import balances in Phase 1.
        </p>
        <span className="mt-4 rounded-full bg-surface-elevated px-3 py-1 text-xs text-zinc-300">
          Phase 1 · Accounts & .mmbak Import
        </span>
      </div>
    </div>
  );
}
