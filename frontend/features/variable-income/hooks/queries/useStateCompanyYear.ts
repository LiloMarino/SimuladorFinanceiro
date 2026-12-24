import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { StateCompanyYear } from "@/types";

/**
 * O resultado de um ano da estatal fundada: os meses, os totais e os anos que existem. Sem ano,
 * vem o do último mês fechado; nulo enquanto nenhum mês fechou.
 */
export function useStateCompanyYear(ticker: string, year: number | null) {
  return useQuery({
    queryKey: queryKeys.stateCompanyYear(ticker, year),
    queryFn: ({ signal }) =>
      apiFetch<StateCompanyYear | null>(
        `/api/variable-income/${ticker}/state-company/months${year === null ? "" : `?year=${year}`}`,
        { signal },
      ),
    staleTime: 0,
  });
}
