import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fundKeys } from "@/shared/hooks/fund-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type { FundDetails, FundReturns } from "@/types";

/** Os meses fechados da gestora contra o CDI. */
export function useFundReturns(fund: Pick<FundDetails, "id" | "last_report">) {
  return useQuery({
    queryKey: fundKeys.returns(fund.id, fund.last_report?.day ?? null),
    queryFn: ({ signal }) => apiFetch<FundReturns>(`/api/funds/${fund.id}/returns`, { signal }),
    placeholderData: keepPreviousData,
  });
}
