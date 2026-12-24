import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { fundKeys } from "@/shared/hooks/fund-keys";
import type { ClosedFundSummary } from "@/types";

/** As gestoras que quebraram ou foram incorporadas. Uma gestora só encerra saindo da lista viva, e por isso os ids dela fazem parte da chave. */
export function useClosedFunds(liveIds: number[]) {
  return useQuery({
    queryKey: fundKeys.closed(liveIds),
    queryFn: ({ signal }) => apiFetch<ClosedFundSummary[]>("/api/funds/closed", { signal }),
    staleTime: 0,
    placeholderData: keepPreviousData,
  });
}
