import React, { useCallback, useEffect, useState } from "react";
import { Outlet, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { FALLBACK_TABS } from "../config/meta";
import { useMeta } from "../hooks/useMeta";
import { useLiveEvents } from "../api/events";
import { fetchSettings } from "../api/queries";
import { applyThemeSettings } from "../theme/theme";
import { Sidebar } from "./Sidebar";
import { BottomBar } from "./BottomBar";
import { TopBar } from "./TopBar";

export function AppShell({ user }) {
  const navigate = useNavigate();
  const { data: meta } = useMeta();
  const [liveConnected, setLiveConnected] = useState(false);

  const { data: settingsValues } = useQuery({
    queryKey: ["settings"],
    queryFn: fetchSettings,
  });

  useEffect(() => {
    if (settingsValues) {
      applyThemeSettings(settingsValues);
    }
  }, [settingsValues]);

  const handleEvent = useCallback((type) => {
    if (type === "connected" || type === "heartbeat") {
      setLiveConnected(true);
    }
  }, []);
  useLiveEvents(handleEvent);

  const tabs = meta?.navigation || FALLBACK_TABS;

  const handleLogout = () => {
    localStorage.removeItem("mm_token");
    navigate("/login", { replace: true });
    window.location.reload();
  };

  return (
    <div className="flex min-h-screen bg-surface-bg text-zinc-100">
      <Sidebar tabs={tabs} version={meta?.version} user={user} onLogout={handleLogout} />
      <div className="flex flex-1 flex-col pb-16 md:pb-0">
        <TopBar liveConnected={liveConnected} user={user} onLogout={handleLogout} />
        <main className="mx-auto w-full max-w-6xl flex-1 p-4 md:p-6">
          <Outlet />
        </main>
      </div>
      <BottomBar tabs={tabs} />
    </div>
  );
}
