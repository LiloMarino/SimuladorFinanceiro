import { keepPreviousData, useInfiniteQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type ApiError from "@/shared/lib/models/ApiError";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useSimulation } from "@/shared/hooks/useSimulation";
import type { StatementPage } from "@/types";
import { effectiveFilters, statementParams, type StatementFilters } from "../../lib/statement-filters";
import { FIRST_STATEMENT_PAGE, nextStatementPageParam, type StatementPageParam } from "../../lib/statement-paging";

/** Linhas por página; a rolagem pede a seguinte. */
const STATEMENT_PAGE_SIZE = 50;

/**
 * O extrato de caixa do jogador, do lançamento mais novo ao mais antigo, uma página por deslocamento sobre o corte da primeira página.
 * A página anterior fica na tela enquanto o filtro troca.
 */
export function useStatement(filters: StatementFilters) {
  const { simulation } = useSimulation();
  const simulationId = simulation?.simulation?.id ?? 0;
  const effective = effectiveFilters(filters);

  return useInfiniteQuery<
    StatementPage,
    ApiError,
    StatementPage[],
    ReturnType<typeof queryKeys.statement>,
    StatementPageParam
  >({
    queryKey: queryKeys.statement(simulationId, effective),
    queryFn: ({ pageParam, signal }) => {
      const params = statementParams(effective);
      params.set("offset", String(pageParam.offset));
      if (pageParam.asOfId !== null) params.set("as_of_id", String(pageParam.asOfId));
      params.set("limit", String(STATEMENT_PAGE_SIZE));
      return apiFetch<StatementPage>(`/api/statement?${params}`, { signal });
    },
    initialPageParam: FIRST_STATEMENT_PAGE,
    getNextPageParam: (_last, pages) => nextStatementPageParam(pages),
    select: (data) => data.pages,
    enabled: simulationId > 0,
    placeholderData: keepPreviousData,
  });
}
