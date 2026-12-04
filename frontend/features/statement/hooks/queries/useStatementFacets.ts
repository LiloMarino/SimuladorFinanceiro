import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useSimulation } from "@/shared/hooks/useSimulation";
import type { StatementFacets } from "@/types";

/** Quantos lançamentos cada tipo e cada ativo têm na carteira, para os filtros da coluna. */
export function useStatementFacets() {
  const { simulation } = useSimulation();
  const simulationId = simulation?.simulation?.id ?? 0;

  return useQuery({
    queryKey: queryKeys.statementFacets(simulationId),
    queryFn: ({ signal }) => apiFetch<StatementFacets>("/api/statement/facets", { signal }),
    enabled: simulationId > 0,
  });
}
