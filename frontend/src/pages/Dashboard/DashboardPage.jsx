import React from "react";
import { BarChart3, MapPin, Target, TrendingUp } from "lucide-react";

export function DashboardPage() {
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white">Dashboard</h1>
          <p className="text-xs text-zinc-400">
            Analytics, actionable insights, decision goals, and spending map
          </p>
        </div>
        <div className="rounded-lg border border-surface-border bg-surface-card px-3 py-1.5 text-xs text-zinc-400">
          Filters: Current Month · All Accounts · All Currencies
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <section className="rounded-xl border border-surface-border bg-surface-card p-4">
          <p className="text-xs text-zinc-400">Income (Current Period)</p>
          <p className="mt-2 text-2xl font-bold text-accent-income">0.00</p>
        </section>
        <section className="rounded-xl border border-surface-border bg-surface-card p-4">
          <p className="text-xs text-zinc-400">Expenses (Current Period)</p>
          <p className="mt-2 text-2xl font-bold text-accent-expense">0.00</p>
        </section>
        <section className="rounded-xl border border-surface-border bg-surface-card p-4">
          <p className="text-xs text-zinc-400">Net Balance</p>
          <p className="mt-2 text-2xl font-bold text-white">0.00</p>
        </section>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <section className="rounded-xl border border-surface-border bg-surface-card p-4">
          <h2 className="text-sm font-semibold text-zinc-100">Decision Goals & Monthly Effectiveness</h2>
          <p className="mb-4 text-xs text-zinc-400">Validate financial decisions automatically each month</p>
          <div className="flex flex-col items-center rounded-lg border border-dashed border-surface-border px-6 py-10 text-center">
            <Target className="mb-3 h-9 w-9 text-zinc-500" />
            <p className="text-sm font-medium text-zinc-200">No decision goals configured</p>
            <p className="mt-1 max-w-sm text-xs text-zinc-400">
              Set category caps or savings targets to see monthly adherence scores and next-step prompts.
            </p>
            <span className="mt-3 rounded-full bg-surface-elevated px-3 py-1 text-[11px] text-zinc-300">
              Phase 4 · Goal Engine
            </span>
          </div>
        </section>

        <section className="rounded-xl border border-surface-border bg-surface-card p-4">
          <h2 className="text-sm font-semibold text-zinc-100">Spending Location Map</h2>
          <p className="mb-4 text-xs text-zinc-400">Spend hotspots plotted from transaction coordinates</p>
          <div className="flex flex-col items-center rounded-lg border border-dashed border-surface-border px-6 py-10 text-center">
            <MapPin className="mb-3 h-9 w-9 text-zinc-500" />
            <p className="text-sm font-medium text-zinc-200">No mapped transactions yet</p>
            <p className="mt-1 max-w-sm text-xs text-zinc-400">
              Transactions saved with latitude & longitude will plot interactive spend dots here.
            </p>
            <span className="mt-3 rounded-full bg-surface-elevated px-3 py-1 text-[11px] text-zinc-300">
              Phase 4 · Spending Map
            </span>
          </div>
        </section>
      </div>

      <section className="rounded-xl border border-surface-border bg-surface-card p-4">
        <h2 className="text-sm font-semibold text-zinc-100">Advanced Analytics & Insights</h2>
        <p className="mb-4 text-xs text-zinc-400">Interactive ECharts drill-downs and anomaly callouts</p>
        <div className="grid gap-4 md:grid-cols-2">
          <div className="flex flex-col items-center rounded-lg border border-dashed border-surface-border px-6 py-10 text-center">
            <BarChart3 className="mb-3 h-9 w-9 text-zinc-500" />
            <p className="text-sm font-medium text-zinc-200">Category & Cashflow Charts</p>
            <p className="mt-1 text-xs text-zinc-400">Donut breakdown, monthly trend, and budget gauges.</p>
          </div>
          <div className="flex flex-col items-center rounded-lg border border-dashed border-surface-border px-6 py-10 text-center">
            <TrendingUp className="mb-3 h-9 w-9 text-zinc-500" />
            <p className="text-sm font-medium text-zinc-200">Actionable Decision Insights</p>
            <p className="mt-1 text-xs text-zinc-400">Flags unusual category spikes vs. prior months.</p>
          </div>
        </div>
      </section>
    </div>
  );
}
