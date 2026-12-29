import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { DebentureQuote } from "@/types";

/** O que o valor digitado rende se a debênture for levada ao vencimento: o bruto, o imposto e o líquido. */
export function useDebentureProjection(id: string, amount: string) {
  const debouncedAmount = useSettledValue(amount || "0", 300);
  return useQuery({
    queryKey: queryKeys.debentureProjection(id, debouncedAmount),
    queryFn: ({ signal }) =>
      apiFetch<DebentureQuote>(`/api/debentures/${id}/projection?amount=${encodeURIComponent(debouncedAmount)}`, {
        signal,
        activeAccount: true,
      }),
    placeholderData: keepPreviousData,
    enabled: Number(debouncedAmount) > 0,
  });
}
