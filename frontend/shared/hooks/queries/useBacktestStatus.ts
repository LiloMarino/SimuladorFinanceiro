import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { applyRealtime, applyRealtimeDelta } from "@/shared/lib/realtime/apply-realtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import type { BacktestStatus } from "@/types";
import { applyProgress, EMPTY_STATUS } from "@/shared/lib/backtest-progress";

/** O andamento do backtest que roda (vazio quando não há): a consulta mais os avisos de cada 20 pregões. */
export function useBacktestStatus() {
  const queryClient = useQueryClient();

  useRealtime("backtest_started", (status) => {
    void applyRealtime(queryClient, queryKeys.backtestStatus(), status);
  });
  useRealtime("backtest_progress", (event) => {
    // Sem o início guardado (aba aberta no meio), a consulta traz o estado inteiro
    void applyRealtimeDelta<BacktestStatus>(queryClient, queryKeys.backtestStatus(), (current) =>
      current.progress ? applyProgress(current, event) : null,
    );
  });
  useRealtime("backtest_ended", () => {
    void applyRealtime(queryClient, queryKeys.backtestStatus(), EMPTY_STATUS);
    void queryClient.invalidateQueries({ queryKey: queryKeys.simulationList() });
  });

  return useQuery({
    queryKey: queryKeys.backtestStatus(),
    queryFn: ({ signal }) => apiFetch<BacktestStatus>("/api/backtest/status", { signal }),
  });
}
