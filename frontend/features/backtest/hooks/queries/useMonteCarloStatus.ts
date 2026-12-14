import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import type { MonteCarloStatus } from "@/types";

const EMPTY_STATUS: MonteCarloStatus = { progress: null, participants: [] };

/** O andamento da rodada de futuros (vazio quando não há): a consulta ao abrir e os avisos a cada futuro pronto. */
export function useMonteCarloStatus() {
  const queryClient = useQueryClient();

  useRealtime("monte_carlo_started", (status) => {
    queryClient.setQueryData(queryKeys.monteCarloStatus(), status);
  });
  useRealtime("monte_carlo_progress", (progress) => {
    const current = queryClient.getQueryData<MonteCarloStatus>(queryKeys.monteCarloStatus());
    queryClient.setQueryData(queryKeys.monteCarloStatus(), {
      participants: current?.participants ?? [],
      progress,
    } satisfies MonteCarloStatus);
  });
  useRealtime("monte_carlo_ended", () => {
    queryClient.setQueryData(queryKeys.monteCarloStatus(), EMPTY_STATUS);
    void queryClient.invalidateQueries({ queryKey: queryKeys.monteCarloRuns() });
  });

  return useQuery({
    queryKey: queryKeys.monteCarloStatus(),
    queryFn: ({ signal }) => apiFetch<MonteCarloStatus>("/api/monte-carlo/status", { signal }),
  });
}
