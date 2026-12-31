import { api } from "./client";

export async function fetchMeta() {
  const { data } = await api.get("/meta");
  return data;
}

export async function fetchAuthStatus() {
  const { data } = await api.get("/auth/status");
  return data;
}

export async function fetchMe() {
  const { data } = await api.get("/auth/me");
  return data;
}

export async function fetchSettings() {
  const { data } = await api.get("/settings");
  return data.values;
}

export async function patchSettings(values) {
  const { data } = await api.patch("/settings", { values });
  return data.values;
}

export async function fetchLogs(params = {}) {
  const { data } = await api.get("/logs", { params });
  return data;
}
