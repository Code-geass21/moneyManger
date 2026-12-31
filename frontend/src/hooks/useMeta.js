import { useQuery } from "@tanstack/react-query";
import { fetchMeta } from "../api/queries";

export function useMeta() {
  return useQuery({
    queryKey: ["meta"],
    queryFn: fetchMeta,
  });
}
