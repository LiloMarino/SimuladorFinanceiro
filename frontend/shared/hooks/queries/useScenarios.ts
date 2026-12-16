import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { ScenarioSummary } from "@/types";

/** Os cenários históricos em ordem de dificuldade, com a melhor medalha do jogador em cada um. */
export function useScenarios({ enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.scenarios(),
    queryFn: ({ signal }) => apiFetch<ScenarioSummary[]>("/api/scenarios", { signal }),
    enabled,
  });
}
