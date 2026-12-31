import React, { useState } from "react";

const GUIDES = [
  {
    title: "How to record an Income, Expense, or Transfer",
    body: "Open the Transactions tab and tap the red + button. Choose Income (blue), Expense (red), or Transfer (white). Enter the amount, pick a currency, select Category → Subcategory and Account, optionally pin a map location or fill custom fields, and tap Save.",
  },
  {
    title: "How Transfers and Fees work",
    body: "A transfer moves money between two accounts without inflating total Income or Expense. If a transfer has a fee, the fee is saved as a linked expense that edits or deletes alongside the transfer.",
  },
  {
    title: "Using Decision Goals on the Dashboard",
    body: "Create a decision goal (such as capping dining spend or hitting a monthly savings target). Each month, your ledger numbers are evaluated automatically against the goal to report an effectiveness score.",
  },
  {
    title: "Automated Backups to Two Host Locations",
    body: "Configure backup interval (in days) and retention count under Settings → Backup. Keep the secondary host backup toggle enabled so every scheduled backup is saved to both primary and secondary locations.",
  },
  {
    title: "Understanding Activity Logs",
    body: "Every create, edit, delete, backup, or setting update is written to the Logs tab in plain English so you can verify changes easily without technical knowledge.",
  },
];

export function HelpPage() {
  const [query, setQuery] = useState("");
  const filtered = GUIDES.filter(
    (g) =>
      g.title.toLowerCase().includes(query.toLowerCase()) ||
      g.body.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-white">Help & User Guide</h1>
        <p className="text-xs text-zinc-400">
          Step-by-step guides for recording transactions, managing accounts, and safeguarding data
        </p>
      </div>

      <input
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Search help topics (e.g., transfer, backup, goal)..."
        className="w-full rounded-lg border border-surface-border bg-surface-card px-3 py-2 text-xs text-white outline-none focus:border-accent-expense"
      />

      <div className="space-y-3">
        {filtered.map((guide) => (
          <section key={guide.title} className="rounded-xl border border-surface-border bg-surface-card p-4">
            <h2 className="mb-1.5 text-sm font-semibold text-zinc-100">{guide.title}</h2>
            <p className="text-sm leading-relaxed text-zinc-300">{guide.body}</p>
          </section>
        ))}
      </div>
    </div>
  );
}
