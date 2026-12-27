import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { StockGrade } from "@/types";

/** A nota de risco de uma empresa da bolsa e o histórico mensal dela; a nota muda só na virada do mês. */
export function useStockGrade(ticker: string, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.stockGrade(ticker),
    queryFn: ({ signal }) => apiFetch<StockGrade>(`/api/debentures/grades/${ticker}`, { signal }),
    enabled,
    retry: false,
  });
}
