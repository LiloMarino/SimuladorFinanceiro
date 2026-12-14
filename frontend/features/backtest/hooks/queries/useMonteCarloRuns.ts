import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { MonteCarloRun } from "@/types";

/** As rodadas salvas, da mais recente para a mais antiga. */
export function useMonteCarloRuns() {
  return useQuery({
    queryKey: queryKeys.monteCarloRuns(),
    queryFn: ({ signal }) => apiFetch<MonteCarloRun[]>("/api/monte-carlo/runs", { signal }),
  });
}

/** Uma rodada salva, aberta pelo número. */
export function useMonteCarloRun(id: number) {
  return useQuery({
    queryKey: queryKeys.monteCarloRun(id),
    queryFn: ({ signal }) => apiFetch<MonteCarloRun>(`/api/monte-carlo/runs/${id}`, { signal }),
  });
}
