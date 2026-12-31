import { useQuery } from "@tanstack/react-query";
import { fetchAuthStatus, fetchMe } from "../api/queries";

export function useAuthStatus() {
  return useQuery({
    queryKey: ["auth-status"],
    queryFn: fetchAuthStatus,
  });
}

export function useCurrentUser(enabled = true) {
  return useQuery({
    queryKey: ["me"],
    queryFn: fetchMe,
    enabled: enabled && Boolean(localStorage.getItem("mm_token")),
    retry: false,
  });
}
