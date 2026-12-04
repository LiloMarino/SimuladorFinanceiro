import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useSimulation } from "@/shared/hooks/useSimulation";
import type { StatementSummary } from "@/types";
import { effectiveFilters, statementParams, type StatementFilters } from "../../lib/statement-filters";

/** O que os lançamentos filtrados puseram e tiraram do caixa, e quantos são. */
export function useStatementSummary(filters: StatementFilters) {
  const { simulation } = useSimulation();
  const simulationId = simulation?.simulation?.id ?? 0;
  const effective = effectiveFilters(filters);

  return useQuery({
    queryKey: queryKeys.statementSummary(simulationId, effective),
    queryFn: ({ signal }) =>
      apiFetch<StatementSummary>(`/api/statement/summary?${statementParams(effective)}`, { signal }),
    enabled: simulationId > 0,
    placeholderData: keepPreviousData,
  });
}
