import React from "react";

export function Button({ children, variant = "primary", className = "", ...props }) {
  const styles = {
    primary: "bg-accent-expense text-white hover:opacity-90 disabled:opacity-50",
    secondary: "border border-surface-border bg-surface-elevated text-zinc-200 hover:bg-zinc-700/60",
    ghost: "text-zinc-300 hover:bg-surface-elevated",
  };
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition ${styles[variant]} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}
