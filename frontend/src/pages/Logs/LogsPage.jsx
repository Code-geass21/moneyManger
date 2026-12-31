import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ScrollText } from "lucide-react";
import { fetchLogs } from "../../api/queries";
import { formatTimestamp } from "../../utils/format";

export function LogsPage() {
  const [search, setSearch] = useState("");
  const [entityType, setEntityType] = useState("");

  const { data: logs = [], isLoading } = useQuery({
    queryKey: ["logs", search, entityType],
    queryFn: () => {
      const params = {};
      if (search) params.search = search;
      if (entityType) params.entity_type = entityType;
      return fetchLogs(params);
    },
  });

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-white">Activity Logs</h1>
        <p className="text-xs text-zinc-400">Plain-English history of every modification, easy for anyone to read</p>
      </div>

      <div className="flex flex-wrap gap-2">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search logs..."
          className="flex-1 rounded-lg border border-surface-border bg-surface-card px-3 py-2 text-xs text-white outline-none focus:border-accent-expense"
        />
        <select
          value={entityType}
          onChange={(e) => setEntityType(e.target.value)}
          className="rounded-lg border border-surface-border bg-surface-card px-3 py-2 text-xs text-white"
        >
          <option value="">All Areas</option>
          <option value="user">User & Auth</option>
          <option value="setting">Settings</option>
          <option value="transaction">Transactions</option>
          <option value="account">Accounts</option>
          <option value="budget">Budgets</option>
          <option value="backup">Backups</option>
        </select>
      </div>

      {isLoading ? (
        <p className="text-xs text-zinc-400">Loading activity history...</p>
      ) : logs.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-surface-border bg-surface-card/40 px-6 py-12 text-center">
          <ScrollText className="mb-3 h-9 w-9 text-zinc-500" />
          <p className="text-sm font-medium text-zinc-200">No matching activity logs</p>
          <p className="mt-1 text-xs text-zinc-400">
            Change any setting in the Settings tab to see a plain-English record appear here immediately.
          </p>
        </div>
      ) : (
        <section className="rounded-xl border border-surface-border bg-surface-card p-4">
          <ul className="divide-y divide-surface-border">
            {logs.map((item) => (
              <li
                key={item.id}
                className="flex flex-wrap items-start justify-between gap-2 py-3 first:pt-0 last:pb-0"
              >
                <div>
                  <p className="text-sm text-zinc-100">{item.summary_text}</p>
                  <p className="mt-0.5 text-[11px] text-zinc-400">
                    Area: <span className="capitalize">{item.entity_type}</span> · Action:{" "}
                    <span className="capitalize">{item.action}</span>
                  </p>
                </div>
                <span className="text-[11px] text-zinc-500">{formatTimestamp(item.created_at)}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
