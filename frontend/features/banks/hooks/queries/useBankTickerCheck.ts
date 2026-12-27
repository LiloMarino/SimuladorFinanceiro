import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import type { FundTickerCheck } from "@/types";

/** A conferência do código no servidor: livre, fora do formato ou já em uso. */
export function useBankTickerCheck(ticker: string, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: bankKeys.tickerCheck(ticker),
    queryFn: ({ signal }) =>
      apiFetch<FundTickerCheck>(`/api/banks/ticker-check?ticker=${encodeURIComponent(ticker)}`, { signal }),
    enabled,
    staleTime: 0,
  });
}
