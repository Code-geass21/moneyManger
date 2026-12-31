import React, { useState } from "react";
import { MapPin } from "lucide-react";
import { Sheet } from "../../components/ui/Sheet";
import { Button } from "../../components/ui/Button";

const MODES = [
  { key: "income", label: "Income", activeClass: "border-accent-income text-accent-income" },
  { key: "expense", label: "Expense", activeClass: "border-accent-expense text-accent-expense" },
  { key: "transfer", label: "Transfer", activeClass: "border-zinc-200 text-white" },
];

export function TransactionForm({ onClose }) {
  const [mode, setMode] = useState("expense");

  return (
    <Sheet title={mode} onClose={onClose}>
      <div className="mb-4 grid grid-cols-3 gap-2">
        {MODES.map((m) => (
          <button
            key={m.key}
            onClick={() => setMode(m.key)}
            className={`rounded-lg border py-2 text-xs font-semibold transition ${
              mode === m.key ? m.activeClass : "border-surface-border text-zinc-400 hover:text-zinc-200"
            }`}
          >
            {m.label}
          </button>
        ))}
      </div>

      <div className="space-y-3 text-xs text-zinc-400">
        <div className="flex items-center justify-between border-b border-surface-border pb-2">
          <span>Amount & Currency (₹ / DH)</span>
          <span className="text-zinc-500">Calculator keypad · Phase 2</span>
        </div>
        <div className="flex items-center justify-between border-b border-surface-border pb-2">
          <span>
            {mode === "transfer" ? "From / To Account + Fees" : "Category → Subcategory & Account"}
          </span>
          <span className="text-zinc-500">Two-pane picker · Phase 2</span>
        </div>
        <div className="flex items-center justify-between border-b border-surface-border pb-2">
          <span>Note (Autocomplete) & Tags</span>
          <span className="text-zinc-500">History suggestions · Phase 2</span>
        </div>
        <div className="flex items-center justify-between border-b border-surface-border pb-2">
          <span className="flex items-center gap-1.5">
            <MapPin className="h-3.5 w-3.5" /> Map Location (Lat / Lng) & Custom Fields
          </span>
          <span className="text-zinc-500">Phase 2</span>
        </div>
      </div>

      <div className="mt-5 flex justify-end">
        <Button variant="secondary" onClick={onClose}>
          Close Preview
        </Button>
      </div>
    </Sheet>
  );
}
