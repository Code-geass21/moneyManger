import React, { useState } from "react";
import { ChevronLeft, ChevronRight, Plus, ReceiptText } from "lucide-react";
import { TransactionForm } from "../TransactionForm/TransactionForm";

const SUB_TABS = ["Daily", "Calendar", "Monthly", "Total", "Note"];

export function TransactionsPage() {
  const [activeSubTab, setActiveSubTab] = useState("Daily");
  const [sheetOpen, setSheetOpen] = useState(false);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between rounded-xl border border-surface-border bg-surface-card px-4 py-3">
        <div className="flex items-center gap-3">
          <button className="rounded p-1 text-zinc-400 hover:bg-surface-elevated hover:text-white">
            <ChevronLeft className="h-4 w-4" />
          </button>
          <span className="text-sm font-semibold text-white">Dec 2026</span>
          <button className="rounded p-1 text-zinc-400 hover:bg-surface-elevated hover:text-white">
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
        <span className="text-xs text-zinc-400">Scrollable ledger · Budgets, Geo & Custom Fields</span>
      </div>

      <div className="grid grid-cols-5 border-b border-surface-border text-center text-xs font-medium">
        {SUB_TABS.map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveSubTab(tab)}
            className={`pb-2.5 transition ${
              activeSubTab === tab
                ? "border-b-2 border-accent-expense text-white"
                : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-3 rounded-xl border border-surface-border bg-surface-card py-3 text-center">
        <div>
          <p className="text-[11px] text-zinc-400">Income</p>
          <p className="text-sm font-semibold text-accent-income">0.00</p>
        </div>
        <div>
          <p className="text-[11px] text-zinc-400">Expenses</p>
          <p className="text-sm font-semibold text-accent-expense">0.00</p>
        </div>
        <div>
          <p className="text-[11px] text-zinc-400">Total</p>
          <p className="text-sm font-semibold text-white">0.00</p>
        </div>
      </div>

      <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-surface-border bg-surface-card/40 px-6 py-14 text-center">
        <ReceiptText className="mb-3 h-10 w-10 text-zinc-500" />
        <h3 className="text-base font-medium text-zinc-200">No data available ({activeSubTab})</h3>
        <p className="mt-1 max-w-md text-xs text-zinc-400">
          Tap + to preview the Income / Expense / Transfer sheet. Full entry, calculator keypad, map
          pin picker, autocomplete, and custom fields unlock in Phase 2.
        </p>
      </div>

      <button
        onClick={() => setSheetOpen(true)}
        aria-label="Add transaction"
        className="fixed bottom-20 right-5 flex h-14 w-14 items-center justify-center rounded-full bg-accent-expense text-white shadow-lg transition hover:scale-105 md:bottom-8 md:right-8"
      >
        <Plus className="h-6 w-6" />
      </button>

      {sheetOpen && <TransactionForm onClose={() => setSheetOpen(false)} />}
    </div>
  );
}
