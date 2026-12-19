import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { MonteCarloSetup } from "@/types";

/** Os limites da rodada de muitos futuros e a configuração de partida: a da rodada salva `from` (rodar de novo) ou a da última rodada iniciada. */
export function useMonteCarloSetup(from?: number) {
  return useQuery({
    queryKey: queryKeys.monteCarloSetup(from),
    queryFn: ({ signal }) =>
      apiFetch<MonteCarloSetup>(`/api/monte-carlo/setup${from === undefined ? "" : `?from=${from}`}`, { signal }),
    // O nome livre e a última configuração mudam a cada rodada: cada abertura pede de novo
    staleTime: 0,
    gcTime: 0,
  });
}
