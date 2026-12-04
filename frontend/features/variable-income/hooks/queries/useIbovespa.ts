import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtimeDelta } from "@/shared/lib/realtime/apply-realtime";
import type { IbovespaPoint } from "@/types";
import { mergeIbovespaPoint } from "../../lib/chart-compare";

/** Fechamento diário do Ibovespa até a data da partida; o ponto de cada pregão chega por `ibovespa_update`. */
export function useIbovespa(enabled = true) {
  const queryClient = useQueryClient();

  useRealtime(
    "ibovespa_update",
    ({ point }) => {
      void applyRealtimeDelta<IbovespaPoint[]>(queryClient, queryKeys.ibovespa(), (current) =>
        mergeIbovespaPoint(current, point),
      );
    },
    enabled,
  );

  return useQuery({
    queryKey: queryKeys.ibovespa(),
    queryFn: ({ signal }) => apiFetch<IbovespaPoint[]>("/api/market/ibovespa", { signal }),
    enabled,
  });
}
