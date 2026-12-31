import React from "react";
import { X } from "lucide-react";

export function Sheet({ title, onClose, children }) {
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-black/60 md:items-center">
      <div className="w-full max-w-lg rounded-t-2xl border border-surface-border bg-surface-card p-5 md:rounded-2xl">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-base font-semibold capitalize text-white">{title}</h2>
          <button onClick={onClose} aria-label="Close" className="rounded p-1 text-zinc-400 hover:text-white">
            <X className="h-5 w-5" />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
