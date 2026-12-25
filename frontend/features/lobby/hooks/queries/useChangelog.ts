import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { Changelog } from "@/types";

/** A versão instalada e as novidades de cada versão: o dado vale enquanto o app está aberto. */
export function useChangelog() {
  return useQuery({
    queryKey: queryKeys.changelog(),
    queryFn: ({ signal }) => apiFetch<Changelog>("/api/version/changelog", { signal }),
    staleTime: Infinity,
  });
}
