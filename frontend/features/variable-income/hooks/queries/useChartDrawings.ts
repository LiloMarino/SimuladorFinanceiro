import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { ChartDrawings } from "@/types";

/** Desenhos que o jogador fez no gráfico do ativo nesta partida; a tela os busca ao abrir. */
export function useChartDrawings(ticker: string, enabled = true) {
  return useQuery({
    queryKey: queryKeys.chartDrawings(ticker),
    queryFn: ({ signal }) => apiFetch<ChartDrawings>(`/api/variable-income/${ticker}/drawings`, { signal }),
    enabled,
  });
}
