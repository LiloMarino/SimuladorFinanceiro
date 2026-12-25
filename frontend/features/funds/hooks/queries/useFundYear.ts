import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fundKeys } from "@/shared/hooks/fund-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type { FundDetails, FundYear } from "@/types";

/** Um ano de resultado da gestora; com `year` nulo, o do último mês fechado. */
export function useFundYear(fund: Pick<FundDetails, "id" | "last_report">, year: number | null) {
  return useQuery({
    queryKey: fundKeys.year(fund.id, fund.last_report?.day ?? null, year),
    queryFn: ({ signal }) =>
      apiFetch<FundYear | null>(`/api/funds/${fund.id}/months${year === null ? "" : `?year=${year}`}`, { signal }),
    placeholderData: keepPreviousData,
  });
}
