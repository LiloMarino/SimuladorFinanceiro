import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { SimulationListItem } from "@/types";

/** Uma partida salva, no mesmo formato de cada item da lista: onde parou, quem venceu e as regras. */
export function useSavedSimulation(simulationId: number) {
  return useQuery({
    queryKey: queryKeys.savedSimulation(simulationId),
    queryFn: ({ signal }) => apiFetch<SimulationListItem>(`/api/simulation/${simulationId}`, { signal }),
    // A mesma partida volta a ser jogada e termina em outro dia: cada abertura relê onde ela parou.
    refetchOnMount: "always",
  });
}
