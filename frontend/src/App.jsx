import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "./layout/AppShell";
import { useAuthStatus, useCurrentUser } from "./hooks/useAuth";
import { SetupPage } from "./pages/Setup/SetupPage";
import { LoginPage } from "./pages/Login/LoginPage";
import { DashboardPage } from "./pages/Dashboard/DashboardPage";
import { TransactionsPage } from "./pages/Transactions/TransactionsPage";
import { AccountsPage } from "./pages/Accounts/AccountsPage";
import { SettingsPage } from "./pages/Settings/SettingsPage";
import { LogsPage } from "./pages/Logs/LogsPage";
import { HelpPage } from "./pages/Help/HelpPage";

export default function App() {
  const { data: status, isLoading: statusLoading, refetch: refetchStatus } = useAuthStatus();
  const hasToken = Boolean(localStorage.getItem("mm_token"));
  const { data: user, isLoading: userLoading, refetch: refetchUser } = useCurrentUser(hasToken);

  if (statusLoading || (hasToken && userLoading)) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-surface-bg text-sm text-zinc-400">
        Connecting to Money Manager...
      </div>
    );
  }

  const handleAuthenticated = async () => {
    await refetchStatus();
    await refetchUser();
    window.location.href = "/dashboard";
  };

  if (status?.needs_setup) {
    return <SetupPage onAuthenticated={handleAuthenticated} />;
  }

  if (!user) {
    return <LoginPage onAuthenticated={handleAuthenticated} />;
  }

  return (
    <Routes>
      <Route element={<AppShell user={user} />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/transactions" element={<TransactionsPage />} />
        <Route path="/accounts" element={<AccountsPage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="/logs" element={<LogsPage />} />
        <Route path="/help" element={<HelpPage />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Route>
    </Routes>
  );
}
