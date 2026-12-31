import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { fetchSettings, patchSettings } from "../../api/queries";
import { useMeta } from "../../hooks/useMeta";

export function SettingsPage() {
  const queryClient = useQueryClient();
  const { data: meta } = useMeta();
  const [savedNotice, setSavedNotice] = useState("");

  const { data: settingsData } = useQuery({
    queryKey: ["settings"],
    queryFn: fetchSettings,
  });

  const mutation = useMutation({
    mutationFn: patchSettings,
    onSuccess: (nextValues) => {
      queryClient.setQueryData(["settings"], nextValues);
      queryClient.invalidateQueries({ queryKey: ["logs"] });
      setSavedNotice("Saved & logged");
      setTimeout(() => setSavedNotice(""), 2500);
    },
  });

  const registry = meta?.settings_registry || {};
  const sections = Object.entries(registry).reduce((acc, [key, spec]) => {
    const sec = spec.section || "general";
    if (!acc[sec]) acc[sec] = [];
    acc[sec].push({ key, ...spec });
    return acc;
  }, {});

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white">Settings & Administration</h1>
          <p className="text-xs text-zinc-400">
            Categories, accounts, transfers, budgets, tags, carry-over, language, theme, security & dual backups
          </p>
        </div>
        {savedNotice && (
          <span className="rounded-full bg-emerald-500/15 px-3 py-1 text-xs font-medium text-emerald-400">
            {savedNotice}
          </span>
        )}
      </div>

      <section className="rounded-xl border border-surface-border bg-surface-card p-4">
        <h2 className="text-sm font-semibold text-zinc-100">Data & Structure Managers</h2>
        <p className="mb-3 text-xs text-zinc-400">Dedicated editors unlock across Phases 1–3</p>
        <div className="grid gap-2 text-xs text-zinc-300 sm:grid-cols-2 lg:grid-cols-4">
          {[
            "Expense & Income Categories",
            "Account Groups & Accounts",
            "Transfer & Carry-Over Rules",
            "Budgets & Tags",
            "Custom Field Definitions",
            "Admin & Password Protection",
            "Import (.mmbak / CSV)",
            "Dual-Location Scheduled Backups",
          ].map((item) => (
            <div key={item} className="rounded-lg border border-surface-border bg-surface-bg px-3 py-2.5">
              {item}
            </div>
          ))}
        </div>
      </section>

      {Object.entries(sections).map(([sectionName, fields]) => (
        <section key={sectionName} className="rounded-xl border border-surface-border bg-surface-card p-4">
          <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-zinc-400">
            {sectionName}
          </h2>
          <div className="divide-y divide-surface-border">
            {fields.map((field) => {
              const currentVal = settingsData?.[field.key] ?? field.default;
              return (
                <div
                  key={field.key}
                  className="flex flex-wrap items-center justify-between gap-3 py-3 first:pt-0 last:pb-0"
                >
                  <div>
                    <p className="text-sm font-medium text-zinc-100">{field.label}</p>
                    {field.help && <p className="text-xs text-zinc-400">{field.help}</p>}
                  </div>
                  <div>
                    {field.control === "toggle" && (
                      <input
                        type="checkbox"
                        checked={Boolean(currentVal)}
                        onChange={(e) => mutation.mutate({ [field.key]: e.target.checked })}
                        className="h-4 w-4 accent-accent-expense"
                      />
                    )}
                    {field.control === "select" && (
                      <select
                        value={String(currentVal)}
                        onChange={(e) => mutation.mutate({ [field.key]: e.target.value })}
                        className="rounded-lg border border-surface-border bg-surface-bg px-3 py-1.5 text-xs text-white"
                      >
                        {(field.options || []).map((opt) => (
                          <option key={opt} value={opt}>
                            {opt}
                          </option>
                        ))}
                      </select>
                    )}
                    {field.control === "number" && (
                      <input
                        type="number"
                        min={field.min}
                        max={field.max}
                        value={Number(currentVal)}
                        onChange={(e) => mutation.mutate({ [field.key]: Number(e.target.value) })}
                        className="w-24 rounded-lg border border-surface-border bg-surface-bg px-3 py-1.5 text-xs text-white"
                      />
                    )}
                    {field.control === "color" && (
                      <input
                        type="color"
                        value={String(currentVal)}
                        onChange={(e) => mutation.mutate({ [field.key]: e.target.value })}
                        className="h-8 w-12 cursor-pointer rounded border border-surface-border bg-transparent"
                      />
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
}
