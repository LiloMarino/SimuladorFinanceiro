import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { StatePricePoint } from "@/types";

/** O preço e o valor justo da estatal fundada no fim de cada mês, desde a fundação. */
export function useStateCompanyHistory(ticker: string) {
  return useQuery({
    queryKey: queryKeys.stateCompanyHistory(ticker),
    queryFn: ({ signal }) =>
      apiFetch<StatePricePoint[]>(`/api/variable-income/${ticker}/state-company/history`, { signal }),
    staleTime: 0,
  });
}
