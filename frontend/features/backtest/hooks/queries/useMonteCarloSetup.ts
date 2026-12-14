import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { MonteCarloSetup } from "@/types";

/** Os limites da rodada de muitos futuros: anos por futuro, quantidade de futuros e de participantes. */
export function useMonteCarloSetup() {
  return useQuery({
    queryKey: queryKeys.monteCarloSetup(),
    queryFn: ({ signal }) => apiFetch<MonteCarloSetup>("/api/monte-carlo/setup", { signal }),
    // O nome livre muda a cada rodada salva: cada abertura pede de novo
    staleTime: 0,
    gcTime: 0,
  });
}
