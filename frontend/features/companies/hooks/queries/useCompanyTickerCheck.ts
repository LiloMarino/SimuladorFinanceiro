import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type { FundTickerCheck } from "@/types";
import { companyKeys } from "../company-keys";

/** A conferência da sigla no servidor: livre, fora do formato ou já em uso. */
export function useCompanyTickerCheck(ticker: string, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: companyKeys.tickerCheck(ticker),
    queryFn: ({ signal }) =>
      apiFetch<FundTickerCheck>(`/api/companies/ticker-check?ticker=${encodeURIComponent(ticker)}`, { signal }),
    enabled,
    staleTime: 0,
  });
}
